"""
Analysis for "test-time scaling on a personal device" (Kinetics on Apple Silicon).

Reads:   results_v2/timing.jsonl, results_v2/accuracy2.jsonl
Writes:  outputs/summary.md, outputs/*.png, outputs/configs.csv

Run (inside kinetics-project, with .venv active):
  pip install numpy matplotlib
  python analyze.py
"""

import csv
import itertools
import json
import os
from collections import Counter

import numpy as np

IN = "results_v2"
OUT = "outputs"
ORDER = ["0.6B", "1.7B", "4B", "8B", "14B", "R1-1.5B", "R1-7B", "R1-14B", "4B-3bit", "4B-6bit", "4B-8bit"]
KS = [1, 2, 4, 8]
N_BOOT = 1000
rng = np.random.default_rng(0)


def read_jsonl(p):
    with open(p) as f:
        return [json.loads(l) for l in f if l.strip()]


# ------------------------------------------------------------------ 1. cost model
def fit_cost_model(timing):
    """ms per decode step = a (shared weight read) + c*b (per-sequence) + k*b*ctx/1000 (KV read)"""
    fits, report = {}, []
    for m in ORDER:
        rows = [r for r in timing if r["model"] == m]
        if not rows:
            continue
        X = np.array([[1, r["batch"], r["batch"] * r["context_tokens"] / 1000] for r in rows])
        y = np.array([r["ms_per_step"] for r in rows])
        coef, *_ = np.linalg.lstsq(X, y, rcond=None)
        err = float(np.mean(np.abs(X @ coef - y) / y) * 100)
        fits[m] = coef
        a, c, k = coef
        share4k = a / (a + c + k * 4.096) * 100
        report.append((m, a, c, k, err, share4k))
    return fits, report


def predict_ms(fit, lengths, prompt_len, weights=True):
    a, c, k = fit
    a = a if weights else 0.0
    L = np.asarray(lengths, dtype=float)
    return a * L.max() + c * L.sum() + k * np.sum(prompt_len * L + L * L / 2) / 1000


# ------------------------------------------------------------------ 2. per-problem metrics
def norm(s):
    return (s or "").replace(" ", "").strip()


def per_problem_metrics(r, B, k):
    """Expected maj@k, cov@k and costs over all k-subsets of the 8 samples, for one problem."""
    pb = r["per_budget"][str(B)]
    lens = [min(L, B) for L in r["lengths"]]
    subs = list(itertools.combinations(range(len(lens)), k))
    maj = cov = 0.0
    for S in subs:
        c = [pb["correct"][i] for i in S]
        p = [norm(pb["preds"][i]) for i in S]
        cov += any(c)
        votes = Counter(x for x in p if x)
        if votes:
            best = votes.most_common(1)[0][1]
            winners = [v for v, n in votes.items() if n == best]
            maj += sum(any(c[j] for j in range(k) if p[j] == w) for w in winners) / len(winners)
    return maj / len(subs), cov / len(subs), subs, lens


def build_table(acc, fits, calib):
    table = []  # one row per (model, budget, k) with per-problem arrays
    for m in ORDER:
        R = [r for r in acc if r["model"] == m]
        if not R or m not in fits:
            continue
        for B in sorted(R[0]["budgets"]):
            for k in KS:
                maj, cov, lap, kin = [], [], [], []
                for r in R:
                    mj, cv, subs, lens = per_problem_metrics(r, B, k)
                    maj.append(mj)
                    cov.append(cv)
                    lap.append(np.mean([predict_ms(fits[m], [lens[i] for i in S], r["prompt_len"])
                                        for S in subs]) * calib[m] / 1000)
                    kin.append(np.mean([predict_ms(fits[m], [lens[i] for i in S], r["prompt_len"], False)
                                        for S in subs]) * calib[m] / 1000)
                table.append(dict(model=m, budget=B, k=k, maj=np.array(maj), cov=np.array(cov),
                                  lap=float(np.mean(lap)), kin=float(np.mean(kin))))
    return table


def ci(x):
    idx = rng.integers(0, len(x), size=(N_BOOT, len(x)))
    means = x[idx].mean(axis=1)
    return float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def frontier(table, metric, cost):
    out, top = [], -1
    for r in sorted(table, key=lambda r: r[cost]):
        v = r[metric].mean()
        if v > top + 0.005:
            out.append(r)
            top = v
    return out


def label(r):
    return f"{r['model']} {r['budget']//1024}K x{r['k']}"


# ------------------------------------------------------------------ main
def main():
    os.makedirs(OUT, exist_ok=True)
    timing = read_jsonl(os.path.join(IN, "timing.jsonl"))
    acc = read_jsonl(os.path.join(IN, "accuracy2.jsonl"))
    md = ["# Analysis summary\n"]

    fits, report = fit_cost_model(timing)
    md.append("## 1. Cost model (ms per decode step = a + c*b + k*b*ctx/1000)\n")
    md.append("| model | a: shared weight read (ms) | c: per try (ms) | k: per try per 1K ctx (ms) | fit error | share of 1-try step spent on weights @4K |")
    md.append("|---|---|---|---|---|---|")
    for m, a, c, k, err, share in report:
        md.append(f"| {m} | {a:.2f} | {c:.2f} | {k:.3f} | {err:.1f}% | {share:.0f}% |")

    # calibration against real end-to-end decode times
    calib = {}
    md.append("\n## 2. Validation on real runs (8 parallel tries, 8K budget)\n")
    md.append("| model | predicted total (s) | measured total (s) | scale factor | per-problem error after scaling |")
    md.append("|---|---|---|---|---|")
    for m in ORDER:
        R = [r for r in acc if r["model"] == m]
        if not R or m not in fits:
            continue
        pr = np.array([predict_ms(fits[m], r["lengths"], r["prompt_len"]) / 1000 for r in R])
        me = np.array([r["decode_time"] for r in R])
        calib[m] = me.sum() / pr.sum()
        e = np.mean(np.abs(pr * calib[m] - me) / me) * 100
        md.append(f"| {m} | {pr.sum():.0f} | {me.sum():.0f} | {calib[m]:.2f} | {e:.1f}% |")

    table = build_table(acc, fits, calib)

    with open(os.path.join(OUT, "configs.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["model", "budget", "k", "maj", "maj_lo", "maj_hi", "cov", "cov_lo", "cov_hi",
                    "laptop_s", "kinetics_style_s"])
        for r in table:
            w.writerow([r["model"], r["budget"], r["k"], f"{r['maj'].mean():.3f}", *[f"{v:.3f}" for v in ci(r["maj"])],
                        f"{r['cov'].mean():.3f}", *[f"{v:.3f}" for v in ci(r["cov"])],
                        f"{r['lap']:.1f}", f"{r['kin']:.1f}"])

    md.append("\n## 3. Accuracy with 95% bootstrap intervals (1 try; 8 tries with voting; 8 tries best-of)\n")
    md.append("| model | budget | 1 try | maj@8 | cov@8 | laptop s (1 try) | laptop s (8 tries) |")
    md.append("|---|---|---|---|---|---|---|")
    get = {(r["model"], r["budget"], r["k"]): r for r in table}
    for m in ORDER:
        for B in [2048, 4096, 8192]:
            if (m, B, 1) not in get:
                continue
            r1, r8 = get[(m, B, 1)], get[(m, B, 8)]
            f = lambda x: f"{x.mean():.2f} [{ci(x)[0]:.2f}-{ci(x)[1]:.2f}]"
            md.append(f"| {m} | {B} | {f(r1['maj'])} | {f(r8['maj'])} | {f(r8['cov'])} | {r1['lap']:.0f} | {r8['lap']:.0f} |")

    md.append("\n## 4. Cost of k tries relative to 1 try (8K budget)\n")
    md.append("| model | " + " | ".join(f"k={k} laptop / Kinetics" for k in KS[1:]) + " |")
    md.append("|---|" + "---|" * (len(KS) - 1))
    for m in ORDER:
        if (m, 8192, 1) not in get:
            continue
        b = get[(m, 8192, 1)]
        cells = [f"{get[(m, 8192, k)]['lap']/b['lap']:.2f}x / {get[(m, 8192, k)]['kin']/b['kin']:.2f}x" for k in KS[1:]]
        md.append(f"| {m} | " + " | ".join(cells) + " |")

    md.append("\n## 5. Pareto frontiers (best accuracy for the cost)\n")
    for metric in ["maj", "cov"]:
        for cost, name in [("lap", "real laptop cost"), ("kin", "Kinetics-style cost (weights free)")]:
            f = frontier(table, metric, cost)
            md.append(f"- **{metric}, {name}:** " + " -> ".join(f"{label(r)} ({r[metric].mean():.2f})" for r in f))

    md.append("\n## 6. Best choice for a given laptop time per question\n")
    scale = np.median([r["lap"] / r["kin"] for r in table])
    md.append(f"(Kinetics-style planner uses its own cost x {scale:.2f}, the median laptop/Kinetics ratio.)\n")
    for metric in ["maj", "cov"]:
        md.append(f"\n**metric: {metric}**\n")
        md.append("| time budget | laptop-aware choice | acc | Kinetics-style choice | acc | its real time |")
        md.append("|---|---|---|---|---|---|")
        for T in [10, 20, 30, 45, 60, 90, 120, 180, 300, 600]:
            ok = [r for r in table if r["lap"] <= T]
            if not ok:
                continue
            bl = max(ok, key=lambda r: r[metric].mean())
            okk = [r for r in table if r["kin"] * scale <= T]
            bk = max(okk, key=lambda r: r[metric].mean()) if okk else None
            if bk:
                over = " (OVER)" if bk["lap"] > T else ""
                md.append(f"| {T}s | {label(bl)} | {bl[metric].mean():.3f} | {label(bk)} | "
                          f"{bk[metric].mean():.3f} | {bk['lap']:.0f}s{over} |")

    with open(os.path.join(OUT, "summary.md"), "w") as f:
        f.write("\n".join(md) + "\n")

    # ------------------------------------------------------------------ figures
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colors = dict(zip(ORDER, ["#9aa5b1", "#5b8def", "#e8833a", "#3aa76d", "#a35bd6", "#c2a86b", "#d6566d", "#3fb8c9", "#f2b5a0", "#b35c1e", "#6b2f0a"]))

    # Fig 1: cost of k tries, laptop vs Kinetics-style
    fig, ax = plt.subplots(figsize=(5, 3.6))
    for m in ORDER:
        if (m, 8192, 1) in get:
            b = get[(m, 8192, 1)]
            ax.plot(KS, [get[(m, 8192, k)]["lap"] / b["lap"] for k in KS], "o-", color=colors[m], label=m)
    ax.plot(KS, KS, "k--", label="Kinetics-style (k×)")
    ax.set_xlabel("parallel tries k")
    ax.set_ylabel("cost relative to 1 try")
    ax.set_xticks(KS)
    ax.set_title("Cost of parallel tries on Apple M5 Pro (8K budget)")
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig1_parallel_cost.png"), dpi=200)

    # Fig 2: accuracy vs laptop time, all configs, frontier
    for metric, name in [("maj", "majority vote"), ("cov", "best-of-k (verifier)")]:
        fig, ax = plt.subplots(figsize=(6, 4))
        for m in ORDER:
            pts = [r for r in table if r["model"] == m]
            ax.scatter([r["lap"] for r in pts], [r[metric].mean() for r in pts], color=colors[m], s=18, label=m)
        for cost, style, nm in [("lap", "-", "laptop-optimal"), ("kin", ":", "Kinetics-style-optimal")]:
            f = frontier(table, metric, cost)
            ax.plot([r["lap"] for r in f], [r[metric].mean() for r in f], style, color="k", lw=1.2, label=nm)
        ax.set_xscale("log")
        ax.set_xlabel("real time per question on laptop (s, log)")
        ax.set_ylabel(f"accuracy ({name})")
        ax.set_title("Accuracy vs real laptop time (hard MATH)")
        ax.legend(fontsize=7, ncol=2)
        fig.tight_layout()
        fig.savefig(os.path.join(OUT, f"fig2_frontier_{metric}.png"), dpi=200)

    # Fig 3: share of step time on weight reads
    fig, ax = plt.subplots(figsize=(5, 3.4))
    ms = [r[0] for r in report]
    ax.bar(ms, [r[5] for r in report], color=[colors[m] for m in ms])
    ax.set_ylabel("% of 1-try step time")
    ax.set_title("Time spent re-reading weights (4K context)")
    ax.set_ylim(0, 100)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig3_weight_share.png"), dpi=200)

    print(f"Done. See {OUT}/summary.md and the PNG figures.")


if __name__ == "__main__":
    main()
