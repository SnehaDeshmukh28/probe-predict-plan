"""
Experiment v3: AIME (the benchmark Kinetics used) + energy measurement on Apple Silicon.

Needs experiment_v2.py in the same folder (reuses its grading and budget-forcing code).

Stages:
  download  - fetch AIME 2024 + AIME 2025 (60 problems)
  run       - 4 parallel tries per problem, thinking budgets 4K/8K/16K (budget forcing)
  summary   - accuracy, time and energy per model/budget (reads results_v3/power.txt if present)

Energy: run macOS powermetrics in a SECOND Terminal tab before starting `run`:
  sudo powermetrics -i 1000 --samplers cpu_power,gpu_power -o results_v3/power.txt
The run stage first records 60 s of idle power (baseline), then logs start/end times
of every problem so energy can be matched to each problem afterwards.
"""

import argparse
import json
import os
import re
import time
from collections import Counter
from datetime import datetime

import experiment_v2 as ev2
from experiment_v2 import (MODELS, append_jsonl, batch_generate, forced_answers, is_correct,
                           last_boxed, load, make_sampler, normalize, read_jsonl, reset_memory,
                           stats_dict)

OUT = "results_v3"
PROMPT_SUFFIX = "\n\nPlease reason step by step, and put your final answer within \\boxed{}."


def load_aime():
    from datasets import load_dataset

    probs = []
    for ex in load_dataset("HuggingFaceH4/aime_2024", split="train"):
        probs.append({"id": f"2024-{ex['id']}", "problem": ex["problem"], "answer": str(ex["answer"]).strip()})
    for ex in load_dataset("MathArena/aime_2025", split="train"):
        probs.append({"id": f"2025-{ex['problem_idx']}", "problem": ex["problem"], "answer": str(ex["answer"]).strip()})
    return probs


def aime_correct(pred, gold):
    if pred is None:
        return False
    p = normalize(pred).lstrip("0") or "0"
    g = normalize(gold).lstrip("0") or "0"
    try:
        return int(float(p)) == int(float(g))
    except ValueError:
        return is_correct(pred, gold)


def stage_run(models, n_problems, n_samples, budgets, idle_seconds):
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, "aime.jsonl")
    problems = load_aime()[:n_problems]
    done = {(r["model"], r["id"]) for r in read_jsonl(path)}
    sampler = make_sampler(temp=0.6, top_p=0.95, top_k=20)
    max_b = max(budgets)

    if idle_seconds > 0:
        print(f"Measuring idle power for {idle_seconds}s (keep the Mac untouched)...")
        t0 = time.time()
        time.sleep(idle_seconds)
        append_jsonl(os.path.join(OUT, "idle.jsonl"), {"t_start": t0, "t_end": time.time()})

    for key in models:
        todo = [p for p in problems if (key, p["id"]) not in done]
        if not todo:
            print(f"{key}: already complete")
            continue
        model, tok = load(MODELS[key])
        print(f"\n=== AIME {key}: {len(todo)} problems x {n_samples} tries, budgets {budgets} ===")
        t_all = time.time()
        for i, p in enumerate(todo):
            msgs = [{"role": "user", "content": p["problem"] + PROMPT_SUFFIX}]
            prompt = tok.apply_chat_template(msgs, add_generation_prompt=True, enable_thinking=True)
            if isinstance(prompt, str):
                prompt = tok.encode(prompt)
            prompt = list(prompt)
            reset_memory()
            t_start = time.time()
            r = batch_generate(model, tok, [prompt] * n_samples, max_tokens=max_b,
                               sampler=sampler, return_token_ids=True)
            t_gen_end = time.time()
            lengths = [len(t) for t in r.token_ids]
            per_budget, force_time = {}, 0.0
            for b in sorted(budgets):
                natural = [n < b and n < max_b for n in lengths]
                preds = [last_boxed(t.split("</think>")[-1]) if nat else None
                         for t, nat in zip(r.texts, natural)]
                cut = [j for j, nat in enumerate(natural) if not nat]
                if cut:
                    reset_memory()
                    fp, ft = forced_answers(model, tok, prompt, [r.token_ids[j] for j in cut], b)
                    force_time += ft
                    for j, pr in zip(cut, fp):
                        preds[j] = pr
                correct = [aime_correct(pr, p["answer"]) for pr in preds]
                per_budget[str(b)] = {"preds": preds, "correct": correct, "forced": [not x for x in natural]}
            row = {"model": key, "id": p["id"], "answer": p["answer"], "budgets": budgets,
                   "lengths": lengths, "per_budget": per_budget, "prompt_len": len(prompt),
                   "t_start": t_start, "t_gen_end": t_gen_end, "force_time": round(force_time, 2),
                   **stats_dict(r.stats)}
            append_jsonl(path, row)
            append_jsonl(os.path.join(OUT, f"texts_{key}.jsonl"), {"model": key, "id": p["id"], "texts": r.texts})
            eta = (time.time() - t_all) / (i + 1) * (len(todo) - i - 1) / 60
            line = " ".join(f"{b // 1024}K:{sum(per_budget[str(b)]['correct'])}/{n_samples}" for b in sorted(budgets))
            print(f"  [{i+1}/{len(todo)}] {p['id']} correct {line} | avg {sum(lengths)//n_samples} tok "
                  f"| {r.stats.wall_time/60:.1f}min | ~{eta:.0f} min left for {key}")
        del model
        reset_memory()
    print("\nAIME run done.")


# ------------------------------------------------------------------ energy
HDR = re.compile(r"\*\*\* Sampled system activity \((.+?)\) \(([\d.]+)ms elapsed\)")
COMB = re.compile(r"Combined Power \(CPU \+ GPU \+ ANE\):\s*([\d.]+)\s*mW")
CPU = re.compile(r"^CPU Power:\s*([\d.]+)\s*mW", re.M)
GPU = re.compile(r"^GPU Power:\s*([\d.]+)\s*mW", re.M)


def parse_power(path):
    """Return list of (unix_time_end_of_sample, seconds, watts)."""
    if not os.path.exists(path):
        return []
    text = open(path, errors="ignore").read()
    parts = HDR.split(text)
    out = []
    for i in range(1, len(parts) - 2, 3):
        stamp, ms, body = parts[i], float(parts[i + 1]), parts[i + 2]
        try:
            t = datetime.strptime(re.sub(r"\s+", " ", stamp).strip(), "%a %b %d %H:%M:%S %Y %z").timestamp()
        except ValueError:
            continue
        m = COMB.search(body)
        if m:
            w = float(m.group(1)) / 1000
        else:
            c, g = CPU.search(body), GPU.search(body)
            if not (c or g):
                continue
            w = (float(c.group(1)) if c else 0) / 1000 + (float(g.group(1)) if g else 0) / 1000
        out.append((t, ms / 1000, w))
    return out


def energy_between(samples, t0, t1):
    joules, covered = 0.0, 0.0
    for t_end, dur, w in samples:
        s, e = t_end - dur, t_end
        overlap = max(0.0, min(e, t1) - max(s, t0))
        joules += w * overlap
        covered += overlap
    return joules if covered > 0.8 * (t1 - t0) else None


def stage_summary():
    rows = read_jsonl(os.path.join(OUT, "aime.jsonl"))
    if not rows:
        print("No AIME results yet.")
        return
    samples = parse_power(os.path.join(OUT, "power.txt"))
    idle = read_jsonl(os.path.join(OUT, "idle.jsonl"))
    idle_w = None
    if samples and idle:
        e = energy_between(samples, idle[-1]["t_start"], idle[-1]["t_end"])
        if e:
            idle_w = e / (idle[-1]["t_end"] - idle[-1]["t_start"])
    print(f"\nPower samples: {len(samples)} | idle power: "
          f"{idle_w:.1f} W" if idle_w else f"\nPower samples: {len(samples)} | idle power: n/a")

    print("\nAIME (2024+2025), thinking on, budget forcing")
    print(f"{'model':>5} {'probs':>5} {'budget':>6} | {'pass@1':>6} {'maj@4':>6} {'cov@4':>6} | "
          f"{'forced%':>7} | {'sec/prob':>8} {'J/prob':>8} {'avg W':>6} {'J per correct (maj)':>20}")
    for key in MODELS:
        rs = [r for r in rows if r["model"] == key]
        if not rs:
            continue
        n = len(rs)
        energies = [energy_between(samples, r["t_start"], r["t_gen_end"]) for r in rs] if samples else []
        energies = [e for e in energies if e is not None]
        secs = sum(r["t_gen_end"] - r["t_start"] for r in rs) / n
        for b in sorted(rs[0]["budgets"]):
            pb = [r["per_budget"][str(b)] for r in rs]
            pass1 = sum(sum(x["correct"]) / len(x["correct"]) for x in pb) / n
            cov = sum(any(x["correct"]) for x in pb) / n
            maj = 0
            for x in pb:
                votes = Counter(normalize(pr) for pr in x["preds"] if pr)
                if votes:
                    top = votes.most_common(1)[0][0]
                    maj += any(c and pr and normalize(pr) == top for pr, c in zip(x["preds"], x["correct"]))
            forced = sum(f for x in pb for f in x["forced"]) / sum(len(x["forced"]) for x in pb)
            if energies and b == max(rs[0]["budgets"]):
                jp = sum(energies) / len(energies)
                e_str = f"{jp:8.0f} {jp/secs:6.1f} {jp*n/max(maj,1):20.0f}"
            else:
                e_str = f"{'':>8} {'':>6} {'':>20}"
            print(f"{key:>5} {n:>5} {b:>6} | {pass1:6.3f} {maj/n:6.3f} {cov:6.3f} | {100*forced:6.1f}% | "
                  f"{secs if b == max(rs[0]['budgets']) else 0:8.1f} {e_str}")
    print("\n(time/energy are for the full run up to the largest budget; smaller budgets are estimated "
          "later from the cost model)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True, choices=["download", "run", "summary"])
    ap.add_argument("--models", nargs="+", default=["1.7B", "4B", "8B"], choices=list(MODELS))
    ap.add_argument("--n-problems", type=int, default=60)
    ap.add_argument("--n-samples", type=int, default=4)
    ap.add_argument("--budgets", nargs="+", type=int, default=[4096, 8192, 16384])
    ap.add_argument("--idle-seconds", type=int, default=60)
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if args.stage == "download":
        probs = load_aime()
        print(f"Loaded {len(probs)} AIME problems. Example answer: {probs[0]['answer']}")
    elif args.stage == "run":
        stage_run(args.models, args.n_problems, args.n_samples, args.budgets, args.idle_seconds)
    else:
        stage_summary()


if __name__ == "__main__":
    main()
