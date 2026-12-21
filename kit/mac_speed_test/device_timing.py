"""
Device kit: measures how fast this Mac runs small language models.

It does three things, all on this Mac only (nothing is uploaded anywhere):
  1. Records the chip name, memory size and macOS version.
  2. Runs a 1-2 minute "probe" that measures this Mac's memory speed and compute speed.
  3. Times 2-3 small AI models at a few text lengths and numbers of parallel tries.

Everything is saved to device_results.json in this folder. The run can be stopped
(Ctrl + C) and started again; it skips whatever is already done.

Usage (normally via run_kit.sh):
  python device_timing.py              # full run
  python device_timing.py --probe-only # just the 2-minute probe
"""

import argparse
import json
import os
import platform
import subprocess
import sys
import time

import mlx.core as mx

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "device_results.json")

MODELS = {
    "1.7B": "mlx-community/Qwen3-1.7B-4bit",
    "4B": "mlx-community/Qwen3-4B-4bit",
    "8B": "mlx-community/Qwen3-8B-4bit",
}
CONTEXTS = [1024, 4096, 8192]
BATCHES = [1, 2, 4, 8]
GEN_TOKENS = 64
KV_OVERHEAD = 1.5


# ------------------------------------------------------------------ helpers
def sh(cmd):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60).stdout.strip()
    except Exception:
        return ""


def device_info():
    gpu = sh("system_profiler SPDisplaysDataType | grep -i 'Total Number of Cores'")
    return {
        "chip": sh("sysctl -n machdep.cpu.brand_string"),
        "memory_gb": round(int(sh("sysctl -n hw.memsize") or 0) / 1e9, 1),
        "gpu_cores": gpu.split(":")[-1].strip() if gpu else "",
        "macos": platform.mac_ver()[0],
        "python": sys.version.split()[0],
        "mlx": getattr(mx, "__version__", "?"),
        "machine": platform.machine(),
    }


def load_results():
    if os.path.exists(OUT):
        with open(OUT) as f:
            return json.load(f)
    return {"device": None, "probe": None, "timing": []}


def save(res):
    tmp = OUT + ".tmp"
    with open(tmp, "w") as f:
        json.dump(res, f, indent=1)
    os.replace(tmp, OUT)


def reset_memory():
    for fn in ("clear_cache", "reset_peak_memory"):
        try:
            getattr(mx, fn)()
        except Exception:
            pass


# ------------------------------------------------------------------ probe
def probe(mem_gb):
    """Memory bandwidth (read-heavy reduction) and matmul throughput, median of repeats."""
    print("Probe 1/2: memory speed ...")
    n_bytes = int(min(2e9, mem_gb * 1e9 * 0.08))  # 2 GB, or less on small Macs
    x = mx.random.uniform(shape=(n_bytes // 2,)).astype(mx.float16)
    mx.eval(x)
    for _ in range(3):
        mx.eval(x.sum())
    bw = []
    for _ in range(15):
        t = time.perf_counter()
        mx.eval(x.sum())
        bw.append(n_bytes / (time.perf_counter() - t) / 1e9)
    del x
    # 4-bit matrix-vector product: the actual operation used when generating one token
    print("Probe 2/2: compute speed ...")
    try:
        return _compute_probe(bw)
    except Exception as e:  # never let the optional compute probe stop the kit
        print(f"   (compute probe skipped: {type(e).__name__})")
        return {"mem_bandwidth_gbs": round(sorted(bw)[len(bw) // 2], 1),
                "mem_bandwidth_max_gbs": round(max(bw), 1)}


def _compute_probe(bw):
    d = 4096
    w = mx.random.normal(shape=(d * 4, d)).astype(mx.float16)
    wq, scales, biases = mx.quantize(w, group_size=64, bits=4)
    mx.eval(wq, scales, biases)
    qmv = []
    for b in [1, 8]:
        v = mx.random.normal(shape=(b, d)).astype(mx.float16)
        for _ in range(5):
            mx.eval(mx.quantized_matmul(v, wq, scales, biases, transpose=True, group_size=64, bits=4))
        ts = []
        for _ in range(30):
            t = time.perf_counter()
            mx.eval(mx.quantized_matmul(v, wq, scales, biases, transpose=True, group_size=64, bits=4))
            ts.append(time.perf_counter() - t)
        qmv.append({"batch": b, "ms": round(1000 * sorted(ts)[len(ts) // 2], 4)})
    a = mx.random.normal(shape=(4096, 4096)).astype(mx.float16)
    mx.eval(a)
    for _ in range(3):
        mx.eval(a @ a)
    fl = []
    for _ in range(10):
        t = time.perf_counter()
        mx.eval(a @ a)
        fl.append(2 * 4096 ** 3 / (time.perf_counter() - t) / 1e12)
    del w, wq, a
    reset_memory()
    out = {
        "mem_bandwidth_gbs": round(sorted(bw)[len(bw) // 2], 1),
        "mem_bandwidth_max_gbs": round(max(bw), 1),
        "fp16_matmul_tflops": round(sorted(fl)[len(fl) // 2], 2),
        "q4_matvec": qmv,
    }
    print(f"   memory speed ~{out['mem_bandwidth_gbs']} GB/s, compute ~{out['fp16_matmul_tflops']} TFLOPS")
    return out


# ------------------------------------------------------------------ timing
def kv_bytes_per_token(model):
    a = model.args
    kv = getattr(a, "num_key_value_heads", None) or a.num_attention_heads
    hd = getattr(a, "head_dim", None) or a.hidden_size // a.num_attention_heads
    return a.num_hidden_layers * kv * hd * 4


def timing(res, models, mem_gb):
    from huggingface_hub import snapshot_download
    from mlx_lm import load
    from mlx_lm.generate import batch_generate

    limit = 0.55 * mem_gb
    done = {(r["model"], r["context_tokens"], r["batch"]) for r in res["timing"]}
    for key in models:
        size_gb = {"1.7B": 1.0, "4B": 2.3, "8B": 4.7}[key]
        if size_gb * 1.3 > limit:
            print(f"\nSkipping {key}: not enough memory on this Mac.")
            continue
        print(f"\nDownloading {key} model (only the first time) ...")
        for attempt in range(5):
            try:
                snapshot_download(MODELS[key])
                break
            except Exception as e:
                print(f"   download interrupted ({type(e).__name__}), retrying in 10 s ...")
                time.sleep(10)
        else:
            print(f"   could not download {key}; skipping it.")
            continue
        model, tok = load(MODELS[key])
        try:
            w_gb = mx.get_active_memory() / 1e9
        except Exception:
            w_gb = size_gb
        kvb = kv_bytes_per_token(model)
        base = tok.encode("The quick brown fox jumps over the lazy dog. " * 2200)
        batch_generate(model, tok, [base[:256]], max_tokens=8)  # warm-up
        print(f"=== timing {key} ===")
        for ctx in CONTEXTS:
            for b in BATCHES:
                if (key, ctx, b) in done:
                    continue
                est = w_gb + KV_OVERHEAD * kvb * b * (ctx + GEN_TOKENS) / 1e9
                if est > limit:
                    print(f"  text {ctx:>5} tokens, {b} tries: skipped (too large for this Mac)")
                    continue
                reset_memory()
                try:
                    r = batch_generate(model, tok, [base[i:i + ctx] for i in range(b)], max_tokens=GEN_TOKENS)
                except RuntimeError as e:
                    if "memory" in str(e).lower():
                        print(f"  text {ctx:>5} tokens, {b} tries: out of memory, skipped")
                        reset_memory()
                        continue
                    raise
                s = r.stats
                ms = 1000 * s.decode_time / max(s.generation_steps, 1)
                res["timing"].append({
                    "model": key, "context_tokens": ctx, "batch": b, "ms_per_step": round(ms, 2),
                    "decode_time": round(s.decode_time, 3), "generation_steps": s.generation_steps,
                    "peak_memory_gb": round(s.peak_memory, 2), "weights_gb": round(w_gb, 2),
                    "kv_bytes_per_token": kvb,
                })
                save(res)
                print(f"  text {ctx:>5} tokens, {b} tries: {ms:7.2f} ms per step")
        del model
        reset_memory()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--probe-only", action="store_true")
    ap.add_argument("--models", nargs="+", default=list(MODELS), choices=list(MODELS))
    args = ap.parse_args()

    if platform.machine() != "arm64":
        sys.exit("This kit needs a Mac with an Apple chip (M1/M2/M3/M4/M5). This Mac is not supported.")
    res = load_results()
    res["device"] = device_info()
    print(f"Device: {res['device']['chip']}, {res['device']['memory_gb']} GB memory, "
          f"{res['device']['gpu_cores']} GPU cores, macOS {res['device']['macos']}")
    save(res)
    if not res.get("probe"):
        res["probe"] = probe(res["device"]["memory_gb"])
        save(res)
    else:
        print("Probe already done.")
    if not args.probe_only:
        timing(res, args.models, res["device"]["memory_gb"])
    print(f"\nALL DONE. Results saved to: {OUT}")
    print("Please send that file (device_results.json) back. You can now delete this folder.")


if __name__ == "__main__":
    main()
