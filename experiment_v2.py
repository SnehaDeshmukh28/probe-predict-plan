"""
Experiment v2: test-time scaling on a personal device (Apple Silicon, MLX).

Question: Kinetics (arXiv 2506.05333) drops the cost of loading model weights
because servers batch thousands of requests. On a laptop (one user), weight
loading is a real cost, but parallel samples can share it. Does that change
which model size / how many tries is best?

Stages (run in this order; each one can be stopped and resumed safely):
  download  - download all models + the dataset (do this first, needs internet)
  timing    - measure decode cost for model x context length x parallel tries
  accuracy  - 50 hard MATH problems x 8 parallel samples per model, thinking ON
  summary   - print a readable table of what has been collected so far

Examples:
  python experiment_v2.py --stage download
  caffeinate -i python experiment_v2.py --stage timing
  caffeinate -i python experiment_v2.py --stage accuracy --models 0.6B 1.7B 4B 8B
  caffeinate -i python experiment_v2.py --stage accuracy --models 14B
  python experiment_v2.py --stage summary

Outputs (in a folder called results_v2/):
  timing.jsonl          one line per (model, context, batch)
  accuracy.jsonl        one line per (model, problem): lengths, answers, correctness, time
  texts_<model>.jsonl   the full generated reasoning, kept so answers can be re-graded later
"""

import argparse
import json
import os
import re
import time
from collections import Counter

import mlx.core as mx
from mlx_lm import load
from mlx_lm.generate import batch_generate
from mlx_lm.sample_utils import make_sampler

MODELS = {
    "0.6B": "mlx-community/Qwen3-0.6B-4bit",
    "1.7B": "mlx-community/Qwen3-1.7B-4bit",
    "4B": "mlx-community/Qwen3-4B-4bit",
    "8B": "mlx-community/Qwen3-8B-4bit",
    "14B": "mlx-community/Qwen3-14B-4bit",
    # second model family (the one Kinetics also used)
    "R1-1.5B": "mlx-community/DeepSeek-R1-Distill-Qwen-1.5B-4bit",
    "R1-7B": "mlx-community/DeepSeek-R1-Distill-Qwen-7B-4bit",
    "R1-14B": "mlx-community/DeepSeek-R1-Distill-Qwen-14B-4bit",
    # quantization test: same Qwen3-4B at different weight precisions (4-bit is "4B" above)
    "4B-3bit": "mlx-community/Qwen3-4B-3bit",
    "4B-6bit": "mlx-community/Qwen3-4B-6bit",
    "4B-8bit": "mlx-community/Qwen3-4B-8bit",
}
OUT = "results_v2"
MEMORY_LIMIT_GB = 36  # skip timing configs estimated above this (you have 48 GB)
KV_OVERHEAD = 1.5     # real peak memory is ~1.5x the raw KV-cache size (measured on M5 Pro)


# ---------------------------------------------------------------- helpers
def reset_memory():
    for fn in ("clear_cache", "reset_peak_memory"):
        try:
            getattr(mx, fn)()
        except Exception:
            pass


def append_jsonl(path, row):
    with open(path, "a") as f:
        f.write(json.dumps(row) + "\n")


def read_jsonl(path):
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def kv_bytes_per_token(model):
    a = model.args
    layers = getattr(a, "num_hidden_layers")
    kv_heads = getattr(a, "num_key_value_heads", None) or getattr(a, "num_attention_heads")
    head_dim = getattr(a, "head_dim", None) or a.hidden_size // a.num_attention_heads
    return layers * kv_heads * head_dim * 2 * 2  # K and V, 2 bytes each


def weights_gb():
    try:
        return mx.get_active_memory() / 1e9
    except Exception:
        return 0.0


def stats_dict(s):
    return {
        "prompt_tokens": s.prompt_tokens,
        "prompt_time": round(s.prompt_time, 3),
        "generation_tokens": s.generation_tokens,
        "generation_steps": s.generation_steps,
        "decode_time": round(s.decode_time, 3),
        "wall_time": round(s.wall_time, 3),
        "peak_memory_gb": round(s.peak_memory, 2),
    }


# ---------------------------------------------------------------- dataset + grading
def load_problems(n):
    from datasets import load_dataset

    ds = load_dataset("HuggingFaceH4/MATH-500", split="test")
    hard = [ex for ex in ds if int(ex["level"]) == 5]
    return [
        {"id": ex["unique_id"], "problem": ex["problem"], "answer": ex["answer"]}
        for ex in hard[:n]
    ]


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
                return text[j + 1 : k]
    return None


def normalize(s):
    s = s.strip().strip("$").strip()
    for a, b in [
        ("\\left", ""), ("\\right", ""), ("\\!", ""), ("\\,", ""), ("\\ ", ""),
        ("dfrac", "frac"), ("tfrac", "frac"), ("^\\circ", ""), ("^{\\circ}", ""),
        ("\\%", ""), ("\\text{", "{"), ("\\mbox{", "{"), (" ", ""),
    ]:
        s = s.replace(a, b)
    s = s.rstrip(".")
    if re.fullmatch(r"\{[^{}]*\}", s):
        s = s[1:-1]
    try:
        return str(float(s.replace(",", "")))
    except ValueError:
        return s


try:
    from math_verify import parse as mv_parse, verify as mv_verify

    HAVE_MV = True
except Exception:
    HAVE_MV = False


def is_correct(pred, gold):
    if pred is None:
        return False
    if HAVE_MV:
        try:
            if mv_verify(mv_parse("$" + gold + "$"), mv_parse("$" + pred + "$")):
                return True
        except Exception:
            pass
    return normalize(pred) == normalize(gold)


# ---------------------------------------------------------------- stages
def stage_download(models):
    from huggingface_hub import snapshot_download

    for key in models:
        print(f"Downloading {MODELS[key]} ...")
        snapshot_download(MODELS[key])
    load_problems(50)
    try:
        import math_verify  # noqa: F401
    except Exception:
        print("\nNOTE: run  pip install math-verify  for more accurate grading.")
    print("\nAll downloads done.")


def stage_timing(models, contexts, batches, gen_tokens):
    path = os.path.join(OUT, "timing.jsonl")
    done = {(r["model"], r["context_tokens"], r["batch"]) for r in read_jsonl(path)}
    for key in models:
        model, tok = load(MODELS[key])
        w_gb = weights_gb()
        kvb = kv_bytes_per_token(model)
        base = tok.encode("The quick brown fox jumps over the lazy dog. " * 8000)
        batch_generate(model, tok, [base[:256]], max_tokens=8)  # warm-up
        print(f"\n=== timing {key} (weights ~{w_gb:.1f} GB, KV {kvb/1e3:.0f} KB/token) ===")
        for ctx in contexts:
            out_of_memory = False
            for b in batches:
                if (key, ctx, b) in done:
                    continue
                est = w_gb + KV_OVERHEAD * kvb * b * (ctx + gen_tokens) / 1e9
                if out_of_memory or est > MEMORY_LIMIT_GB:
                    print(f"ctx={ctx:>6} batch={b:>2} | skipped (needs ~{est:.0f} GB)")
                    continue
                reset_memory()
                prompts = [base[i : i + ctx] for i in range(b)]
                try:
                    r = batch_generate(model, tok, prompts, max_tokens=gen_tokens)
                except RuntimeError as e:
                    if "memory" not in str(e).lower():
                        raise
                    print(f"ctx={ctx:>6} batch={b:>2} | out of memory, skipping this and larger batches")
                    out_of_memory = True
                    reset_memory()
                    continue
                s = stats_dict(r.stats)
                step_ms = 1000 * s["decode_time"] / max(s["generation_steps"], 1)
                row = {"model": key, "context_tokens": ctx, "batch": b,
                       "ms_per_step": round(step_ms, 2), **s}
                append_jsonl(path, row)
                print(f"ctx={ctx:>6} batch={b:>2} | {step_ms:7.2f} ms per step "
                      f"| peak {s['peak_memory_gb']} GB")
        del model
        reset_memory()
    print("\nTiming stage done.")


def stage_accuracy(models, n_problems, n_samples, max_tokens):
    acc_path = os.path.join(OUT, "accuracy.jsonl")
    problems = load_problems(n_problems)
    done = {(r["model"], r["id"]) for r in read_jsonl(acc_path)}
    sampler = make_sampler(temp=0.6, top_p=0.95, top_k=20)  # Qwen3 thinking-mode settings
    for key in models:
        todo = [p for p in problems if (key, p["id"]) not in done]
        if not todo:
            print(f"{key}: already complete")
            continue
        model, tok = load(MODELS[key])
        text_path = os.path.join(OUT, f"texts_{key}.jsonl")
        print(f"\n=== accuracy {key}: {len(todo)} problems x {n_samples} parallel samples, "
              f"up to {max_tokens} tokens each ===")
        t_start = time.time()
        for i, p in enumerate(todo):
            msgs = [{"role": "user", "content": p["problem"] +
                     "\n\nPlease reason step by step, and put your final answer within \\boxed{}."}]
            prompt = tok.apply_chat_template(msgs, add_generation_prompt=True, enable_thinking=True)
            if isinstance(prompt, str):
                prompt = tok.encode(prompt)
            reset_memory()
            r = batch_generate(model, tok, [list(prompt)] * n_samples, max_tokens=max_tokens,
                               sampler=sampler, return_token_ids=True)
            lengths = [len(t) for t in r.token_ids]
            finished = [n < max_tokens for n in lengths]
            preds = [last_boxed(t.split("</think>")[-1]) if f else None
                     for t, f in zip(r.texts, finished)]
            correct = [is_correct(pr, p["answer"]) for pr in preds]
            row = {"model": key, "id": p["id"], "answer": p["answer"], "max_tokens": max_tokens,
                   "lengths": lengths, "finished": finished, "preds": preds,
                   "correct": correct, "prompt_len": len(prompt), **stats_dict(r.stats)}
            append_jsonl(acc_path, row)
            append_jsonl(text_path, {"model": key, "id": p["id"], "texts": r.texts})
            elapsed = time.time() - t_start
            eta_min = elapsed / (i + 1) * (len(todo) - i - 1) / 60
            print(f"  [{i+1}/{len(todo)}] {sum(correct)}/{n_samples} correct | "
                  f"avg {sum(lengths)//n_samples} tokens | {s_fmt(r.stats.wall_time)} "
                  f"| ~{eta_min:.0f} min left for {key}")
        del model
        reset_memory()
    print("\nAccuracy stage done.")


FORCE_THINK = ("\n\nConsidering the limited time by the user, I have to give the solution "
               "based on the thinking directly now.\n</think>\n\nThe final answer is $\\boxed{")
FORCE_ANSWER = "\n\nThe final answer is $\\boxed{"


def forced_answers(model, tok, prompt, ids_list, budget):
    """For samples cut off at `budget` tokens, force the model to stop thinking and answer."""
    prompts = []
    for ids in ids_list:
        prefix = list(ids[:budget])
        tail = FORCE_ANSWER if "</think>" in tok.decode(prefix) else FORCE_THINK
        prompts.append(list(prompt) + prefix + tok.encode(tail))
    r = batch_generate(model, tok, prompts, max_tokens=40)  # greedy
    return [last_boxed("\\boxed{" + t) or t.split("}")[0].strip() for t in r.texts], r.stats.wall_time


def stage_accuracy2(models, n_problems, n_samples, budgets):
    """Accuracy at several thinking budgets from ONE long run per problem.
    Samples that finish before a budget are graded as-is; samples still thinking at that
    budget are cut there and forced to answer (standard 'budget forcing')."""
    path = os.path.join(OUT, "accuracy2.jsonl")
    problems = load_problems(n_problems)
    done = {(r["model"], r["id"]) for r in read_jsonl(path)}
    sampler = make_sampler(temp=0.6, top_p=0.95, top_k=20)
    max_b = max(budgets)
    for key in models:
        todo = [p for p in problems if (key, p["id"]) not in done]
        if not todo:
            print(f"{key}: already complete")
            continue
        model, tok = load(MODELS[key])
        text_path = os.path.join(OUT, f"texts2_{key}.jsonl")
        print(f"\n=== accuracy2 {key}: {len(todo)} problems x {n_samples} parallel samples, "
              f"budgets {budgets} ===")
        t_start = time.time()
        for i, p in enumerate(todo):
            msgs = [{"role": "user", "content": p["problem"] +
                     "\n\nPlease reason step by step, and put your final answer within \\boxed{}."}]
            prompt = tok.apply_chat_template(msgs, add_generation_prompt=True, enable_thinking=True)
            if isinstance(prompt, str):
                prompt = tok.encode(prompt)
            prompt = list(prompt)
            reset_memory()
            r = batch_generate(model, tok, [prompt] * n_samples, max_tokens=max_b,
                               sampler=sampler, return_token_ids=True)
            ids_list = r.token_ids
            lengths = [len(t) for t in ids_list]
            per_budget = {}
            force_time = 0.0
            for b in sorted(budgets):
                natural = [n < b and n < max_b for n in lengths]
                preds = [last_boxed(t.split("</think>")[-1]) if nat else None
                         for t, nat in zip(r.texts, natural)]
                cut = [j for j, nat in enumerate(natural) if not nat]
                if cut:
                    reset_memory()
                    fp, ft = forced_answers(model, tok, prompt, [ids_list[j] for j in cut], b)
                    force_time += ft
                    for j, pr in zip(cut, fp):
                        preds[j] = pr
                correct = [is_correct(pr, p["answer"]) for pr in preds]
                per_budget[str(b)] = {"preds": preds, "correct": correct, "forced": [not x for x in natural]}
            row = {"model": key, "id": p["id"], "answer": p["answer"], "budgets": budgets,
                   "lengths": lengths, "per_budget": per_budget, "prompt_len": len(prompt),
                   "force_time": round(force_time, 2), **stats_dict(r.stats)}
            append_jsonl(path, row)
            append_jsonl(text_path, {"model": key, "id": p["id"], "texts": r.texts})
            elapsed = time.time() - t_start
            eta_min = elapsed / (i + 1) * (len(todo) - i - 1) / 60
            line = " ".join(f"{b}:{sum(per_budget[str(b)]['correct'])}/{n_samples}" for b in sorted(budgets))
            print(f"  [{i+1}/{len(todo)}] correct by budget {line} | avg {sum(lengths)//n_samples} tok "
                  f"| {s_fmt(r.stats.wall_time)} | ~{eta_min:.0f} min left for {key}")
        del model
        reset_memory()
    print("\nAccuracy2 stage done.")


def summary_accuracy2():
    rows = read_jsonl(os.path.join(OUT, "accuracy2.jsonl"))
    if not rows:
        return
    print("\nACCURACY2 (hard MATH, thinking on, budget forcing)")
    print(f"{'model':>5} {'probs':>5} {'budget':>7} | {'pass@1':>6} {'maj@8':>6} {'cov@8':>6} "
          f"| {'forced%':>7} | {'avg tok':>7} {'sec/problem':>11}")
    for key in MODELS:
        rs = [r for r in rows if r["model"] == key]
        if not rs:
            continue
        n = len(rs)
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
            lens = [min(l, b) for r in rs for l in r["lengths"]]
            sec = sum(r["wall_time"] for r in rs) / n
            print(f"{key:>5} {n:>5} {b:>7} | {pass1:6.3f} {maj/n:6.3f} {cov:6.3f} | {100*forced:6.1f}% "
                  f"| {sum(lens)//len(lens):7d} {sec:11.1f}")


def s_fmt(sec):
    return f"{sec:.0f}s" if sec < 120 else f"{sec/60:.1f}min"


def stage_summary():
    rows = read_jsonl(os.path.join(OUT, "accuracy.jsonl"))
    if rows:
        print("\nACCURACY (hard MATH, thinking on)")
        print(f"{'model':>5} {'probs':>5} | {'pass@1':>6} {'maj@8':>6} {'cov@8':>6} "
              f"| {'avg tok':>7} {'trunc%':>6} | {'sec/problem (8 parallel)':>24}")
        for key in MODELS:
            rs = [r for r in rows if r["model"] == key]
            if not rs:
                continue
            n = len(rs)
            pass1 = sum(sum(r["correct"]) / len(r["correct"]) for r in rs) / n
            cov = sum(any(r["correct"]) for r in rs) / n
            maj = 0
            for r in rs:
                votes = Counter(normalize(p) for p in r["preds"] if p is not None)
                if votes:
                    top = votes.most_common(1)[0][0]
                    maj += any(c and normalize(p) == top
                               for p, c in zip(r["preds"], r["correct"]) if p is not None)
            lens = [l for r in rs for l in r["lengths"]]
            trunc = sum(not f for r in rs for f in r["finished"]) / len(lens)
            sec = sum(r["wall_time"] for r in rs) / n
            print(f"{key:>5} {n:>5} | {pass1:6.3f} {maj/n:6.3f} {cov:6.3f} "
                  f"| {sum(lens)//len(lens):7d} {100*trunc:5.1f}% | {sec:24.1f}")
    trows = read_jsonl(os.path.join(OUT, "timing.jsonl"))
    if trows:
        print("\nTIMING (ms per decoding step; each step makes one token for every parallel try)")
        for key in MODELS:
            rs = [r for r in trows if r["model"] == key]
            for ctx in sorted({r["context_tokens"] for r in rs}):
                cells = {r["batch"]: r["ms_per_step"] for r in rs if r["context_tokens"] == ctx}
                line = "  ".join(f"b{b}={cells[b]:.1f}" for b in sorted(cells))
                print(f"{key:>5} ctx={ctx:>6} | {line}")
    summary_accuracy2()
    if not rows and not trows and not read_jsonl(os.path.join(OUT, "accuracy2.jsonl")):
        print("No results yet.")


# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", required=True,
                    choices=["download", "timing", "accuracy", "accuracy2", "summary"])
    ap.add_argument("--budgets", nargs="+", type=int, default=[2048, 4096, 8192])
    ap.add_argument("--models", nargs="+", default=list(MODELS), choices=list(MODELS))
    ap.add_argument("--contexts", nargs="+", type=int, default=[1024, 4096, 8192, 16384])
    ap.add_argument("--batches", nargs="+", type=int, default=[1, 2, 4, 8, 16])
    ap.add_argument("--timing-gen-tokens", type=int, default=64)
    ap.add_argument("--n-problems", type=int, default=50)
    ap.add_argument("--n-samples", type=int, default=8)
    ap.add_argument("--max-tokens", type=int, default=4096)
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)

    if args.stage == "download":
        stage_download(args.models)
    elif args.stage == "timing":
        stage_timing(args.models, args.contexts, args.batches, args.timing_gen_tokens)
    elif args.stage == "accuracy":
        stage_accuracy(args.models, args.n_problems, args.n_samples, args.max_tokens)
    elif args.stage == "accuracy2":
        stage_accuracy2(args.models, args.n_problems, args.n_samples, args.budgets)
    else:
        stage_summary()


if __name__ == "__main__":
    main()
