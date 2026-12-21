"""
Offline test of "agree-and-stop" parallel sampling on a laptop.

Method: launch k tries in parallel (cheap on Apple Silicon). As soon as two tries that
finished naturally give the same answer, stop everything and return it. If no two agree
before the thinking budget B, cut all tries at B (budget forcing) and majority-vote.

Uses recorded per-try lengths/answers, so no new runs are needed. Cost = laptop cost model
with every try truncated at the stopping step.

Run: python early_stop.py   (writes outputs/early_stop.md and fig7_early_stop.png)
"""
import itertools
from collections import Counter

import numpy as np

from analyze import fit_cost_model, norm, predict_ms, read_jsonl
from analyze_v3 import build, calibrate

OUT = "outputs"


def agree_stop(r, B, subset, fit, calib):
    pb = r["per_budget"][str(B)]
    lens = [r["lengths"][i] for i in subset]
    finished = sorted((L, i) for L, i in zip(lens, subset) if L < B)
    seen = Counter()
    t_stop, answer_ok = B, None
    for L, i in finished:
        p = norm(pb["preds"][i])
        if not p:
            continue
        seen[p] += 1
        if seen[p] == 2:
            t_stop = L
            answer_ok = pb["correct"][i]
            break
    if answer_ok is None:  # nobody agreed in time -> majority of (forced) answers at B
        preds = [norm(pb["preds"][i]) for i in subset]
        votes = Counter(p for p in preds if p)
        if votes:
            best = votes.most_common(1)[0][1]
            winners = [v for v, n in votes.items() if n == best]
            answer_ok = sum(any(pb["correct"][i] for i in subset if norm(pb["preds"][i]) == w)
                            for w in winners) / len(winners)
        else:
            answer_ok = 0.0
    capped = [min(L, t_stop) for L in lens]
    sec = predict_ms(fit, capped, r["prompt_len"]) * calib / 1000
    return float(answer_ok), sec, t_stop < B


def evaluate(rows, models, budgets, ks, fits, cal, n_tries):
    res = {}
    for m in models:
        R = [r for r in rows if r["model"] == m]
        for B in budgets:
            for k in ks:
                subs = list(itertools.combinations(range(n_tries), k))
                acc = sec = early = 0.0
                for r in R:
                    for S in subs:
                        a, s, e = agree_stop(r, B, S, fits[m], cal[m])
                        acc += a
                        sec += s
                        early += e
                n = len(R) * len(subs)
                res[(m, B, k)] = (acc / n, sec / n, early / n)
    return res


def frontier(points):
    out, top = [], -1
    for name, acc, sec in sorted(points, key=lambda p: p[2]):
        if acc > top + 0.003:
            out.append((name, acc, sec))
            top = acc
    return out


def main():
    fits, _ = fit_cost_model(read_jsonl("results_v2/timing.jsonl"))
    md = ["# Agree-and-stop parallel sampling (offline evaluation)\n"]
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(10, 3.8))

    sets = []
    mr = read_jsonl("results_v2/accuracy2.jsonl")
    ms = [m for m in ["1.7B", "4B", "8B"] if sum(r["model"] == m for r in mr) >= 100]
    common = set.intersection(*[{r["id"] for r in mr if r["model"] == m} for m in ms])
    mr = [r for r in mr if r["model"] in ms and r["id"] in common]
    sets.append(("MATH (100 problems)", mr, ms, [2048, 4096, 8192], [1, 2, 4, 8], [3, 4, 8], 8))
    ar = read_jsonl("results_v3/aime.jsonl")
    am = sorted({r["model"] for r in ar}, key=lambda m: ["1.7B", "4B", "8B"].index(m))
    sets.append(("AIME (60 problems)", ar, am, [4096, 8192, 16384], [1, 2, 4], [3, 4], 4))

    for ax, (name, rows, models, budgets, base_ks, es_ks, n_tries) in zip(axes, sets):
        cal = calibrate(rows, fits)
        base = build(rows, fits, cal, models, budgets, base_ks)
        es = evaluate(rows, models, budgets, es_ks, fits, cal, n_tries)
        base_pts = [(f"{m} {B//1024}K x{k}", v["maj"].mean(), v["lap"].mean()) for (m, B, k), v in base.items()]
        es_pts = [(f"{m} {B//1024}K stop@2-of-{k}", a, s) for (m, B, k), (a, s, e) in es.items()]
        f_base = frontier(base_pts)
        f_all = frontier(base_pts + es_pts)

        md.append(f"\n## {name}\n")
        md.append("| method | accuracy | laptop s | stopped early |")
        md.append("|---|---|---|---|")
        for (m, B, k), (a, s, e) in es.items():
            md.append(f"| {m} {B//1024}K stop@2-of-{k} | {a:.3f} | {s:.0f} | {100*e:.0f}% |")
        md.append("\n**Best-accuracy-per-time frontier without agree-and-stop:** " +
                  " -> ".join(f"{n} ({a:.2f}, {s:.0f}s)" for n, a, s in f_base))
        md.append("\n**Frontier with agree-and-stop allowed:** " +
                  " -> ".join(f"{n} ({a:.2f}, {s:.0f}s)" for n, a, s in f_all))
        # accuracy gain at matched time budgets
        md.append("\n| time budget | best without | best with agree-and-stop | gain |")
        md.append("|---|---|---|---|")
        for T in sorted({round(s) for _, _, s in f_all}):
            b0 = max([a for _, a, s in base_pts if s <= T], default=np.nan)
            b1 = max([a for _, a, s in base_pts + es_pts if s <= T], default=np.nan)
            md.append(f"| {T}s | {b0:.3f} | {b1:.3f} | {100*(b1-b0):+.1f} pts |")

        ax.scatter([p[2] for p in base_pts], [p[1] for p in base_pts], s=12, c="#9aa5b1", label="fixed k (vote)")
        ax.scatter([p[2] for p in es_pts], [p[1] for p in es_pts], s=16, c="#e8833a", marker="^", label="agree-and-stop")
        ax.plot([p[2] for p in f_base], [p[1] for p in f_base], ":", c="k", label="frontier (fixed)")
        ax.plot([p[2] for p in f_all], [p[1] for p in f_all], "-", c="#d6566d", label="frontier (+agree-stop)")
        ax.set_xscale("log")
        ax.set_xlabel("laptop time per question (s, log)")
        ax.set_ylabel("accuracy")
        ax.set_title(name)
        ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(f"{OUT}/fig7_early_stop.png", dpi=200)
    open(f"{OUT}/early_stop.md", "w").write("\n".join(md) + "\n")
    print("Done. See outputs/early_stop.md and fig7_early_stop.png")


if __name__ == "__main__":
    main()
