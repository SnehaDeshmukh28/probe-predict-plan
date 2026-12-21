"""
Predict a second Mac's decoding speed from (a) the cost model fitted on the reference Mac
and (b) the second Mac's 2-minute probe ONLY. Then compare to what it actually measured.

  a (weight read per step)   scales with 1 / memory bandwidth
  k (KV read per try per ctx) scales with 1 / memory bandwidth
  c (per-try compute)         scales with 1 / matmul throughput

Usage:
  python predict_device.py --ref-timing results_v2/timing.jsonl \
      --ref-probe reference_probe.json --target friend_device_results.json
(reference_probe.json = device_results.json from `device_timing.py --probe-only` on the reference Mac)
"""
import argparse
import json

import numpy as np


def read_jsonl(p):
    return [json.loads(l) for l in open(p) if l.strip()]


def fit(rows):
    X = np.array([[1, r["batch"], r["batch"] * r["context_tokens"] / 1000] for r in rows])
    y = np.array([r["ms_per_step"] for r in rows])
    return np.linalg.lstsq(X, y, rcond=None)[0]


def predict(coef, b, ctx):
    a, c, k = coef
    return a + c * b + k * b * ctx / 1000


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ref-timing", required=True)
    ap.add_argument("--ref-probe", required=True)
    ap.add_argument("--target", required=True)
    ap.add_argument("--variant", default="v2", choices=["v1", "v2", "v2b"])
    args = ap.parse_args()

    ref_t = read_jsonl(args.ref_timing)
    ref_p = json.load(open(args.ref_probe))["probe"]
    tgt = json.load(open(args.target))
    tp = tgt["probe"]
    bw_ratio = ref_p["mem_bandwidth_gbs"] / tp["mem_bandwidth_gbs"]
    tf_ratio = (ref_p.get("fp16_matmul_tflops") or 1) / (tp.get("fp16_matmul_tflops") or 1)
    q = lambda p, b: [x["ms"] for x in p["q4_matvec"] if x["batch"] == b][0]
    q_inc = (q(tp, 8) - q(tp, 1)) / (q(ref_p, 8) - q(ref_p, 1))  # per-try cost of the 4-bit kernel
    q_b1 = q(tp, 1) / q(ref_p, 1)
    variants = {"v1": (bw_ratio, tf_ratio, bw_ratio),   # locked 17 Oct 19:25, before M1 data
                "v2": (bw_ratio, q_inc, bw_ratio),      # primary, locked 17 Oct 21:05, before M5 Pro (Omkar) data
                "v2b": (q_b1, q_inc, bw_ratio)}         # secondary/exploratory, same lock time
    sa, sc, sk = variants[args.variant]
    print(f"Variant {args.variant}: a x{sa:.2f}, c x{sc:.2f}, k x{sk:.2f}")

    print(f"Target: {tgt['device']['chip']} ({tgt['device']['memory_gb']} GB, {tgt['device']['gpu_cores']} GPU cores)")
    print(f"Memory speed: reference {ref_p['mem_bandwidth_gbs']} GB/s vs target {tp['mem_bandwidth_gbs']} GB/s "
          f"(x{bw_ratio:.2f} slower)" )
    print(f"Compute:      reference {ref_p.get('fp16_matmul_tflops')} vs target {tp.get('fp16_matmul_tflops')} TFLOPS\n")

    errs, naive, rows_out = [], [], []
    for m in sorted({r["model"] for r in tgt["timing"]}):
        ref_rows = [r for r in ref_t if r["model"] == m]
        if not ref_rows:
            continue
        a, c, k = fit(ref_rows)
        coef_t = (a * sa, c * sc, k * sk)
        for r in [r for r in tgt["timing"] if r["model"] == m]:
            p = predict(coef_t, r["batch"], r["context_tokens"])
            same = predict((a, c, k), r["batch"], r["context_tokens"])
            e = (p - r["ms_per_step"]) / r["ms_per_step"]
            errs.append(abs(e))
            naive.append(abs((same - r["ms_per_step"]) / r["ms_per_step"]))
            rows_out.append((m, r["context_tokens"], r["batch"], r["ms_per_step"], p, e))
    print(f"{'model':>5} {'ctx':>6} {'tries':>5} | {'measured':>9} {'predicted':>9} {'error':>7}")
    for m, ctx, b, meas, p, e in rows_out:
        print(f"{m:>5} {ctx:>6} {b:>5} | {meas:9.2f} {p:9.2f} {100*e:+6.1f}%")
    print(f"\nPREDICTION ERROR (from probe only): mean {100*np.mean(errs):.1f}%, "
          f"median {100*np.median(errs):.1f}%, worst {100*np.max(errs):.1f}%")
    print(f"Baseline 'assume same speed as reference Mac': mean error {100*np.mean(naive):.1f}%")

    # does the k-try cost ratio (the paper's key quantity) transfer?
    print("\nCost of 8 tries vs 1 try (measured on target):")
    for m in sorted({r["model"] for r in tgt["timing"]}):
        for ctx in [1024, 4096, 8192]:
            d = {r["batch"]: r["ms_per_step"] for r in tgt["timing"] if r["model"] == m and r["context_tokens"] == ctx}
            if 1 in d and 8 in d:
                print(f"  {m} ctx {ctx}: {d[8]/d[1]:.2f}x (Kinetics-style assumption: 8x)")


if __name__ == "__main__":
    main()
