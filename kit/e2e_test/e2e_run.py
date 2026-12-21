"""
End-to-end planner test: solves 20 maths problems with a few model setups on this Mac and
records how long each one really takes. Nothing is uploaded; everything is saved to
e2e_results.jsonl in this folder. Safe to stop (Ctrl + C) and restart; it skips finished work.

Normally started via:  bash run_e2e.sh
"""

import json
import os
import sys
import time

import mlx.core as mx
from mlx_lm import load
from mlx_lm.generate import batch_generate
from mlx_lm.sample_utils import make_sampler

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "e2e_results.jsonl")
PROBLEMS = json.load(open(os.path.join(HERE, "problems_heldout.json")))

MODELS = {"1.7B": "mlx-community/Qwen3-1.7B-4bit", "4B": "mlx-community/Qwen3-4B-4bit"}
# (model, thinking budget in tokens, parallel tries). Chosen in advance by the planners.
MAIN = [("1.7B", 2048, 1), ("4B", 2048, 1), ("4B", 4096, 1)]
BONUS = ("4B", 8192, 1)      # long-thinking check on 5 problems, capped in time
BONUS_PROBLEMS = 5
BONUS_CAP_MIN = 40

SUFFIX = "\n\nPlease reason step by step, and put your final answer within \\boxed{}."
FORCE_THINK = ("\n\nConsidering the limited time by the user, I have to give the solution "
               "based on the thinking directly now.\n</think>\n\nThe final answer is $\\boxed{")
FORCE_ANSWER = "\n\nThe final answer is $\\boxed{"


def reset_memory():
    for fn in ("clear_cache", "reset_peak_memory"):
        try:
            getattr(mx, fn)()
        except Exception:
            pass


def read_done():
    done, have_device = set(), False
    if os.path.exists(OUT):
        for line in open(OUT):
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("type") == "device":
                have_device = True
            elif r.get("type") == "run":
                done.add((r["model"], r["budget"], r["k"], r["id"]))
    return done, have_device


def append(row):
    with open(OUT, "a") as f:
        f.write(json.dumps(row) + "\n")


def last_boxed(text):
    i = text.rfind("\\boxed")
    if i < 0:
        return None
    j = text.find("{", i)
    if j < 0:
        return None
    depth = 0
    for k in range(j, len(text)):
        if text[k] == "{":
            depth += 1
        elif text[k] == "}":
            depth -= 1
            if depth == 0:
                return text[j + 1:k]
    return None


def download(key):
    from huggingface_hub import snapshot_download
    for attempt in range(5):
        try:
            snapshot_download(MODELS[key])
            return True
        except Exception as e:
            print(f"   download interrupted ({type(e).__name__}), retrying in 10 s ...")
            time.sleep(10)
    return False


def solve(model, tok, sampler, p, budget, k):
    msgs = [{"role": "user", "content": p["problem"] + SUFFIX}]
    prompt = tok.apply_chat_template(msgs, add_generation_prompt=True, enable_thinking=True)
    if isinstance(prompt, str):
        prompt = tok.encode(prompt)
    prompt = list(prompt)
    reset_memory()
    t0 = time.perf_counter()
    r = batch_generate(model, tok, [prompt] * k, max_tokens=budget, sampler=sampler,
                       return_token_ids=True)
    t_gen = time.perf_counter() - t0
    ids_list = r.token_ids
    lengths = [len(t) for t in ids_list]
    natural = [n < budget for n in lengths]
    preds = [last_boxed(t.split("</think>")[-1]) if nat else None for t, nat in zip(r.texts, natural)]
    cut = [j for j, nat in enumerate(natural) if not nat]
    forced_texts = {}
    t_force = 0.0
    if cut:
        fprompts = []
        for j in cut:
            prefix = list(ids_list[j][:budget])
            tail = FORCE_ANSWER if "</think>" in tok.decode(prefix) else FORCE_THINK
            fprompts.append(prompt + prefix + tok.encode(tail))
        t1 = time.perf_counter()
        fr = batch_generate(model, tok, fprompts, max_tokens=40)  # greedy, as in the main study
        t_force = time.perf_counter() - t1
        for j, t in zip(cut, fr.texts):
            preds[j] = last_boxed("\\boxed{" + t) or t.split("}")[0].strip()
            forced_texts[j] = t
    s = r.stats
    return {
        "type": "run", "model": None, "budget": budget, "k": k, "id": p["id"], "answer": p["answer"],
        "lengths": lengths, "forced": [not x for x in natural], "preds": preds,
        "prompt_len": len(prompt), "total_s": round(t_gen + t_force, 3), "gen_s": round(t_gen, 3),
        "force_s": round(t_force, 3), "decode_time": round(s.decode_time, 3),
        "prompt_time": round(s.prompt_time, 3), "generation_steps": s.generation_steps,
        "peak_memory_gb": round(s.peak_memory, 2), "texts": r.texts, "forced_texts": forced_texts,
        "finished_at": time.time(),
    }


def main():
    if os.uname().machine != "arm64":
        sys.exit("This test needs a Mac with an Apple chip.")
    done, have_device = read_done()
    if not have_device:
        sys.path.insert(0, HERE)
        from device_timing import device_info, probe
        dev = device_info()
        print(f"Device: {dev['chip']}, {dev['memory_gb']} GB memory, {dev['gpu_cores']} GPU cores")
        pr = probe(dev["memory_gb"])
        append({"type": "device", "device": dev, "probe": pr, "started_at": time.time()})
    else:
        print("Speed probe already done.")

    sampler = make_sampler(temp=0.6, top_p=0.95, top_k=20)
    n = len(PROBLEMS)
    total_jobs = n * len(MAIN)
    print(f"\nMain test: {n} problems x {len(MAIN)} setups. Progress is saved after every problem.\n")
    t_start = time.time()
    jobs_done_now = 0
    for i, p in enumerate(PROBLEMS):
        for key in MODELS:
            todo = [(m, b, k) for (m, b, k) in MAIN if m == key and (m, b, k, p["id"]) not in done]
            if not todo:
                continue
            if not download(key):
                sys.exit(f"Could not download the {key} model. Check the internet and run again.")
            model, tok = load(MODELS[key])
            for (m, b, k) in todo:
                row = solve(model, tok, sampler, p, b, k)
                row["model"] = m
                append(row)
                done.add((m, b, k, p["id"]))
                jobs_done_now += 1
                left = total_jobs - len([d for d in done if d[:3] in MAIN])
                rate = (time.time() - t_start) / jobs_done_now
                print(f"  problem {i + 1:>2}/{n} | {m:>4} {b // 1024}K x{k} | {row['total_s']:6.1f} s "
                      f"| about {left * rate / 60:.0f} min left for the main test")
            del model
            reset_memory()

    print("\nMain test finished. Bonus check (stops by itself after 40 minutes) ...")
    m, b, k = BONUS
    if not download(m):
        sys.exit("Could not download the model for the bonus check.")
    model, tok = load(MODELS[m])
    t_bonus = time.time()
    for i, p in enumerate(PROBLEMS[:BONUS_PROBLEMS]):
        if (m, b, k, p["id"]) in done:
            continue
        if (time.time() - t_bonus) / 60 > BONUS_CAP_MIN:
            print("  bonus time limit reached, stopping here (that's fine).")
            break
        row = solve(model, tok, sampler, p, b, k)
        row["model"] = m
        row["bonus"] = True
        append(row)
        print(f"  bonus problem {i + 1}/{BONUS_PROBLEMS} | {m} {b // 1024}K x{k} | {row['total_s']:6.1f} s")
    print(f"\nALL DONE. Results saved to: {OUT}")
    print("Please send that file (e2e_results.jsonl) back. Thank you!")


if __name__ == "__main__":
    main()
