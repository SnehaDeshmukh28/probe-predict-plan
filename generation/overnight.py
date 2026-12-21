"""
Overnight runs for the paper (run on the main M5 Pro, inside kinetics-project with .venv active).

Parts (run in this order by default; each is resumable, Ctrl + C is safe):
  noise  - repeat a few speed measurements to measure normal run-to-run noise (~15 min)
  math   - the 400 MATH-500 problems not used before, Qwen3 1.7B and 4B, 4 tries each (~15 h)
  gpqa   - GPQA-Diamond (198 science questions), Qwen3 1.7B and 4B, 4 tries each (~15 h)

Usage:
  caffeinate -i python overnight.py              # everything, in order
  caffeinate -i python overnight.py --part math  # one part only
  python overnight.py --status                   # show progress so far

Outputs go to results_v4/. Thinking budgets 2048/4096/8192 come from ONE run up to 8192 tokens,
with budget forcing for tries still thinking at a budget (same method as accuracy2).
NOTE: the GPQA questions must not be published online (the dataset authors ask for this).
"""

import argparse
import json
import os
import re
import time

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "results_v4")
MODELS = {"1.7B": "mlx-community/Qwen3-1.7B-4bit", "4B": "mlx-community/Qwen3-4B-4bit",
          "8B": "mlx-community/Qwen3-8B-4bit"}
RUN_MODELS = ["1.7B", "4B"]
N_TRIES = 4
BUDGETS = [2048, 4096, 8192]

MATH_SUFFIX = "\n\nPlease reason step by step, and put your final answer within \\boxed{}."
GPQA_SUFFIX = ("\n\nPlease reason step by step, and put the letter of the correct option "
               "(A, B, C or D) within \\boxed{}.")
FORCE_THINK = ("\n\nConsidering the limited time by the user, I have to give the solution "
               "based on the thinking directly now.\n</think>\n\nThe final answer is $\\boxed{")
FORCE_ANSWER = "\n\nThe final answer is $\\boxed{"


# ---------------------------------------------------------------- helpers
def mlx():
    import mlx.core as mx
    from mlx_lm import load
    from mlx_lm.generate import batch_generate
    from mlx_lm.sample_utils import make_sampler
    return mx, load, batch_generate, make_sampler


def reset_memory(mx):
    for fn in ("clear_cache", "reset_peak_memory"):
        try:
            getattr(mx, fn)()
        except Exception:
            pass


def read_jsonl(path):
    if not os.path.exists(path):
        return []
    return [json.loads(l) for l in open(path) if l.strip()]


def append(path, row):
    with open(path, "a") as f:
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


def letter(pred):
    if pred is None:
        return None
    m = re.search(r"\b([ABCD])\b", pred.replace("\\text{", " ").replace("(", " ").replace(")", " "))
    return m.group(1) if m else None


def quick_correct(pred, gold, kind):
    """Only for the progress line; final grading is redone offline with the study's grader."""
    if kind == "gpqa":
        return letter(pred) == gold
    if pred is None:
        return False
    try:
        from math_verify import parse, verify
        if verify(parse("$" + gold + "$"), parse("$" + pred + "$")):
            return True
    except Exception:
        pass
    norm = lambda s: s.replace(" ", "").replace("\\dfrac", "\\frac").strip("$ .")
    return norm(pred) == norm(gold)


def s_fmt(sec):
    return f"{sec:.0f}s" if sec < 120 else f"{sec / 60:.1f}min"


# ---------------------------------------------------------------- part: noise
def part_noise():
    mx, load, batch_generate, _ = mlx()
    path = os.path.join(OUT, "timing_repeat.jsonl")
    done = {(r["model"], r["context_tokens"], r["batch"]) for r in read_jsonl(path)}
    for key in ["1.7B", "4B", "8B"]:
        todo = [(c, b) for c in [1024, 4096, 8192] for b in [1, 4, 8] if (key, c, b) not in done]
        if not todo:
            continue
        model, tok = load(MODELS[key])
        base = tok.encode("The quick brown fox jumps over the lazy dog. " * 8000)
        batch_generate(model, tok, [base[:256]], max_tokens=8)  # warm-up
        print(f"=== noise check {key} ===")
        for ctx, b in todo:
            reset_memory(mx)
            r = batch_generate(model, tok, [base[i:i + ctx] for i in range(b)], max_tokens=64)
            s = r.stats
            ms = 1000 * s.decode_time / max(s.generation_steps, 1)
            append(path, {"model": key, "context_tokens": ctx, "batch": b, "ms_per_step": round(ms, 2),
                          "decode_time": round(s.decode_time, 3), "generation_steps": s.generation_steps,
                          "peak_memory_gb": round(s.peak_memory, 2), "t": time.time()})
            print(f"  ctx {ctx:>5}, {b} tries: {ms:7.2f} ms per step")
        del model
        reset_memory(mx)


# ---------------------------------------------------------------- parts: math / gpqa
def build_prompt(tok, item, kind):
    if kind == "math":
        content = item["problem"] + MATH_SUFFIX
    else:
        opts = "\n".join(f"({L}) {c}" for L, c in zip("ABCD", item["choices"]))
        content = item["question"] + "\n\n" + opts + GPQA_SUFFIX
    msgs = [{"role": "user", "content": content}]
    prompt = tok.apply_chat_template(msgs, add_generation_prompt=True, enable_thinking=True)
    if isinstance(prompt, str):
        prompt = tok.encode(prompt)
    return list(prompt)


def forced_answers(batch_generate, model, tok, prompt, ids_list, budget):
    prompts = []
    for ids in ids_list:
        prefix = list(ids[:budget])
        tail = FORCE_ANSWER if "</think>" in tok.decode(prefix) else FORCE_THINK
        prompts.append(prompt + prefix + tok.encode(tail))
    r = batch_generate(model, tok, prompts, max_tokens=40)  # greedy
    return [last_boxed("\\boxed{" + t) or t.split("}")[0].strip() for t in r.texts], r.stats.wall_time


def part_eval(kind):
    mx, load, batch_generate, make_sampler = mlx()
    items = json.load(open(os.path.join(HERE, "math500_rest.json" if kind == "math" else "gpqa_diamond.json")))
    path = os.path.join(OUT, f"{kind}.jsonl")
    done = {(r["model"], r["id"]) for r in read_jsonl(path)}
    sampler = make_sampler(temp=0.6, top_p=0.95, top_k=20)  # Qwen3 thinking-mode settings
    max_b = max(BUDGETS)
    for key in RUN_MODELS:
        todo = [it for it in items if (key, it["id"]) not in done]
        if not todo:
            print(f"{kind} {key}: already complete")
            continue
        model, tok = load(MODELS[key])
        text_path = os.path.join(OUT, f"texts_{kind}_{key}.jsonl")
        print(f"\n=== {kind} {key}: {len(todo)} left of {len(items)}, {N_TRIES} tries each, up to {max_b} tokens ===")
        t_start = time.time()
        for i, it in enumerate(todo):
            prompt = build_prompt(tok, it, kind)
            reset_memory(mx)
            r = batch_generate(model, tok, [prompt] * N_TRIES, max_tokens=max_b, sampler=sampler,
                               return_token_ids=True)
            ids_list = r.token_ids
            lengths = [len(t) for t in ids_list]
            per_budget, force_time = {}, 0.0
            for b in BUDGETS:
                natural = [n < b and n < max_b for n in lengths]
                preds = [last_boxed(t.split("</think>")[-1]) if nat else None for t, nat in zip(r.texts, natural)]
                cut = [j for j, nat in enumerate(natural) if not nat]
                if cut:
                    reset_memory(mx)
                    fp, ft = forced_answers(batch_generate, model, tok, prompt, [ids_list[j] for j in cut], b)
                    force_time += ft
                    for j, pr in zip(cut, fp):
                        preds[j] = pr
                per_budget[str(b)] = {"preds": preds, "forced": [not x for x in natural]}
            s = r.stats
            append(path, {"model": key, "id": it["id"], "answer": it["answer"], "budgets": BUDGETS,
                          "lengths": lengths, "per_budget": per_budget, "prompt_len": len(prompt),
                          "force_time": round(force_time, 2), "prompt_tokens": s.prompt_tokens,
                          "prompt_time": round(s.prompt_time, 3), "generation_tokens": s.generation_tokens,
                          "generation_steps": s.generation_steps, "decode_time": round(s.decode_time, 3),
                          "wall_time": round(s.wall_time, 3), "peak_memory_gb": round(s.peak_memory, 2)})
            append(text_path, {"model": key, "id": it["id"], "texts": r.texts})
            el = time.time() - t_start
            left = el / (i + 1) * (len(todo) - i - 1)
            got = sum(quick_correct(p, it["answer"], kind) for p in per_budget["8192"]["preds"])
            print(f"  [{i + 1}/{len(todo)}] {got}/{N_TRIES} correct at 8K | avg {sum(lengths) // N_TRIES} tok "
                  f"| {s_fmt(s.wall_time)} | ~{left / 3600:.1f} h left for {kind} {key}")
        del model
        reset_memory(mx)


def status():
    for kind, n in [("math", 400), ("gpqa", 198)]:
        rows = read_jsonl(os.path.join(OUT, f"{kind}.jsonl"))
        for key in RUN_MODELS:
            print(f"{kind:>4} {key:>4}: {sum(r['model'] == key for r in rows)}/{n} done")
    print(f"noise: {len(read_jsonl(os.path.join(OUT, 'timing_repeat.jsonl')))}/27 done")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", choices=["noise", "math", "gpqa", "all"], default="all")
    ap.add_argument("--status", action="store_true")
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    if args.status:
        return status()
    if args.part in ("noise", "all"):
        part_noise()
    if args.part in ("math", "all"):
        part_eval("math")
    if args.part in ("gpqa", "all"):
        part_eval("gpqa")
    print("\nALL DONE for this part. Run  python overnight.py --status  to see progress.")


if __name__ == "__main__":
    main()
