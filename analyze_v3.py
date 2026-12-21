"""
Full analysis: MATH (results_v2) + AIME + energy (results_v3) + laptop-aware planner.

Run inside kinetics-project (with .venv active), next to analyze.py:
  python analyze_v3.py
Writes outputs/summary_v3.md and outputs/fig4..fig6 PNGs.
"""

import csv
import itertools
import json
import os
from collections import Counter

import numpy as np

from analyze import ORDER, fit_cost_model, norm, predict_ms, read_jsonl

OUT = "outputs"
rng = np.random.default_rng(0)


# ------------------------------------------------------------------ data
def load_power(path):
    if not os.path.exists(path):
        return None
    rows = list(csv.DictReader(open(path)))
    t = np.array([float(r["t_end_unix"]) for r in rows])
    d = np.array([float(r["seconds"]) for r in rows])
    w = np.array([float(r["watts"]) for r in rows])
    o = np.argsort(t)
    return t[o], d[o], w[o]


def energy_between(power, t0, t1):
    t, d, w = power
    i0, i1 = np.searchsorted(t, t0), np.searchsorted(t, t1 + 2)
    s, e = t[i0:i1] - d[i0:i1], t[i0:i1]
    ov = np.clip(np.minimum(e, t1) - np.maximum(s, t0), 0, None)
    if ov.sum() < 0.8 * (t1 - t0):
        return None
    return float((w[i0:i1] * ov).sum())


# ------------------------------------------------------------------ per-config metrics
def problem_metrics(r, B, k, fit, calib, correct_fn=None):
    pb = r["per_budget"][str(B)]
    lens = [min(L, B) for L in r["lengths"]]
    n = len(lens)
    subs = list(itertools.combinations(range(n), k))
    maj = cov = cost = 0.0
    for S in subs:
        c = [pb["correct"][i] for i in S]
        p = [norm(pb["preds"][i]) for i in S]
        cov += any(c)
        votes = Counter(x for x in p if x)
        if votes:
            best = votes.most_common(1)[0][1]
            winners = [v for v, m in votes.items() if m == best]
            maj += sum(any(c[j] for j in range(k) if p[j] == w) for w in winners) / len(winners)
        cost += predict_ms(fit, [lens[i] for i in S], r["prompt_len"])
    m = len(subs)
    kin = np.mean([predict_ms(fit, [lens[i] for i in S], r["prompt_len"], False) for S in subs])
    return maj / m, cov / m, cost / m * calib / 1000, kin * calib / 1000


def build(rows, fits, calib, models, budgets, ks):
    """dict[(model,B,k)] -> dict(ids, maj[], cov[], lap[], kin[]) per problem"""
    out = {}
    for m in models:
        R = sorted([r for r in rows if r["model"] == m], key=lambda r: r["id"])
        for B in budgets:
            for k in ks:
                vals = [problem_metrics(r, B, k, fits[m], calib[m]) for r in R]
                a = np.array(vals)
                out[(m, B, k)] = dict(ids=[r["id"] for r in R], maj=a[:, 0], cov=a[:, 1],
                                      lap=a[:, 2], kin=a[:, 3])
    return out


def calibrate(rows, fits):
    cal = {}
    for m in fits:
        R = [r for r in rows if r["model"] == m]
        if not R:
            continue
        pr = sum(predict_ms(fits[m], r["lengths"], r["prompt_len"]) / 1000 for r in R)
        cal[m] = sum(r["decode_time"] for r in R) / pr
    return cal


# ------------------------------------------------------------------ planner evaluation
def evaluate_planners(table, metric, budgets_s, n_splits=200):
    """Split problems in half: plan on one half (estimates), score on the other half (real)."""
    keys = list(table)
    ids = table[keys[0]]["ids"]
    n = len(ids)
    res = {T: {"laptop": [], "kinetics": [], "lap_over": [], "kin_over": [], "lap_t": [], "kin_t": []}
           for T in budgets_s}
    for _ in range(n_splits):
        perm = rng.permutation(n)
        cal_idx, test_idx = perm[: n // 2], perm[n // 2:]
        est = {kk: (table[kk][metric][cal_idx].mean(), table[kk]["lap"][cal_idx].mean(),
                    table[kk]["kin"][cal_idx].mean()) for kk in keys}
        scale = np.median([est[kk][1] / est[kk][2] for kk in keys])  # Kinetics planner calibrated to wall-clock
        for T in budgets_s:
            lap_ok = [kk for kk in keys if est[kk][1] <= T]
            kin_ok = [kk for kk in keys if est[kk][2] * scale <= T]
            for name, ok in [("laptop", lap_ok), ("kinetics", kin_ok)]:
                if not ok:
                    res[T][name].append(np.nan)
                    res[T][name[:3] + "_over"].append(np.nan)
                    res[T][name[:3] + "_t"].append(np.nan)
                    continue
                kk = max(ok, key=lambda x: est[x][0])
                real_t = table[kk]["lap"][test_idx].mean()
                acc = table[kk][metric][test_idx].mean()
                res[T][name].append(acc)
                res[T][name[:3] + "_t"].append(real_t)
                res[T][name[:3] + "_over"].append(real_t > T)
    return res


def label(kk):
    m, B, k = kk
    return f"{m} {B // 1024}K x{k}"


# ------------------------------------------------------------------ main
def main():
    os.makedirs(OUT, exist_ok=True)
    timing = read_jsonl("results_v2/timing.jsonl")
    fits, _ = fit_cost_model(timing)
    math_rows = read_jsonl("results_v2/accuracy2.jsonl")
    aime_rows = read_jsonl("results_v3/aime.jsonl")
    power = load_power("results_v3/power.csv")
    md = ["# Analysis v3: MATH + AIME + energy + planner\n"]

    # ---------- energy
    watts = {}
    if power is not None:
        md.append("## 1. Chip power during generation (AIME runs, 4 parallel tries)\n")
        md.append("| model | mean chip W | median per-problem W | energy/problem (kJ) | problems with power data |")
        md.append("|---|---|---|---|---|")
        for m in ORDER:
            R = [r for r in aime_rows if r["model"] == m]
            if not R:
                continue
            per = []
            for r in R:
                e = energy_between(power, r["t_start"], r["t_gen_end"])
                if e:
                    per.append((e, r["t_gen_end"] - r["t_start"]))
            if not per:
                continue
            E, T = np.array(per).T
            watts[m] = E.sum() / T.sum()
            md.append(f"| {m} | {watts[m]:.1f} | {np.median(E / T):.1f} | {E.mean()/1000:.1f} | {len(per)}/{len(R)} |")
        md.append("\n_Chip power = CPU+GPU(+ANE) from powermetrics; excludes display/DRAM/other components._")

    # ---------- AIME table
    aime_models = [m for m in ORDER if any(r["model"] == m for r in aime_rows)]
    cal_a = calibrate(aime_rows, fits)
    aime_tab = build(aime_rows, fits, cal_a, aime_models, [4096, 8192, 16384], [1, 2, 4])
    md.append("\n## 2. AIME 2024+2025 (60 problems): accuracy, laptop time, energy per correct answer\n")
    md.append(f"Cost-model scale factors on AIME runs: " + ", ".join(f"{m} {cal_a[m]:.2f}" for m in cal_a))
    md.append("\n| config | maj@k | cov@k | laptop s | Kinetics-style s | k-try cost vs 1 (laptop) | kJ/question | kJ per correct (maj) |")
    md.append("|---|---|---|---|---|---|---|---|")
    for kk, v in aime_tab.items():
        base = aime_tab[(kk[0], kk[1], 1)]
        e = watts.get(kk[0], np.nan) * v["lap"].mean() / 1000
        acc = v["maj"].mean()
        md.append(f"| {label(kk)} | {acc:.3f} | {v['cov'].mean():.3f} | {v['lap'].mean():.0f} | "
                  f"{v['kin'].mean():.0f} | {v['lap'].mean()/base['lap'].mean():.2f}x | {e:.1f} | "
                  f"{(e/acc if acc else float('nan')):.1f} |")

    # ---------- MATH table (3 models with 100 problems)
    math_models = [m for m in ORDER if sum(r["model"] == m for r in math_rows) >= 100]
    common = set.intersection(*[{r["id"] for r in math_rows if r["model"] == m} for m in math_models])
    math_rows_c = [r for r in math_rows if r["model"] in math_models and r["id"] in common]
    cal_m = calibrate(math_rows_c, fits)
    math_tab = build(math_rows_c, fits, cal_m, math_models, [2048, 4096, 8192], [1, 2, 4, 8])

    # ---------- planner evaluation
    md.append("\n## 3. Planner evaluation (plan on half the problems, score on the other half; 200 random splits)\n")
    md.append("Both planners use the same accuracy estimates; they differ only in the cost model. "
              "The Kinetics-style planner ignores weight-loading and is rescaled to wall-clock with its median ratio.\n")
    planner_out = {}
    for name, tab, budgets_s in [("MATH (100 problems; 1.7B/4B/8B)", math_tab, [15, 20, 30, 45, 60, 90, 120, 180, 300]),
                                 ("AIME (60 problems; 1.7B/4B/8B)", aime_tab, [60, 90, 120, 180, 240, 300, 450, 600])]:
        for metric in ["maj", "cov"]:
            res = evaluate_planners(tab, metric, budgets_s)
            planner_out[(name, metric)] = res
            md.append(f"\n**{name}, metric {metric}**\n")
            md.append("| time budget (s) | laptop-aware acc | Kinetics-style acc | laptop-aware over budget | Kinetics-style over budget | Kinetics-style mean real time |")
            md.append("|---|---|---|---|---|---|")
            for T in budgets_s:
                r = res[T]
                f = lambda x: np.nanmean(x) if len(x) and not np.all(np.isnan(np.array(x, float))) else float("nan")
                md.append(f"| {T} | {f(r['laptop']):.3f} | {f(r['kinetics']):.3f} | "
                          f"{100*f(np.array(r['lap_over'], float)):.0f}% | {100*f(np.array(r['kin_over'], float)):.0f}% | "
                          f"{f(r['kin_t']):.0f}s |")

    with open(os.path.join(OUT, "summary_v3.md"), "w") as fh:
        fh.write("\n".join(md) + "\n")

    # ---------- figures
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    colors = dict(zip(ORDER, ["#9aa5b1", "#5b8def", "#e8833a", "#3aa76d", "#a35bd6", "#c2a86b", "#d6566d", "#3fb8c9", "#f2b5a0", "#b35c1e", "#6b2f0a"]))

    # fig4: AIME accuracy vs laptop time
    fig, ax = plt.subplots(figsize=(6, 4))
    for m in aime_models:
        for k, mk in zip([1, 2, 4], ["o", "s", "^"]):
            pts = [aime_tab[(m, B, k)] for B in [4096, 8192, 16384]]
            ax.plot([p["lap"].mean() for p in pts], [p["maj"].mean() for p in pts], mk + "-",
                    color=colors[m], alpha=0.5 + 0.15 * k / 4, label=f"{m} x{k}")
    ax.set_xscale("log")
    ax.set_xlabel("real time per question on M5 Pro (s, log)")
    ax.set_ylabel("AIME accuracy (majority vote)")
    ax.set_title("AIME: accuracy vs laptop time (4K/8K/16K thinking)")
    ax.legend(fontsize=6, ncol=3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig4_aime_frontier.png"), dpi=200)

    # fig5: energy per correct answer
    if watts:
        fig, ax = plt.subplots(figsize=(5, 3.4))
        xs, ys = [], []
        for m in aime_models:
            v = aime_tab[(m, 16384, 4)]
            e = watts[m] * v["lap"].mean() / 1000
            xs.append(m)
            ys.append(e / v["maj"].mean())
        ax.bar(xs, ys, color=[colors[m] for m in xs])
        ax.set_ylabel("kJ per correct answer")
        ax.set_title("AIME energy per correct answer (16K, 4 tries)")
        fig.tight_layout()
        fig.savefig(os.path.join(OUT, "fig5_energy_per_correct.png"), dpi=200)

    # fig6: planner comparison (MATH maj) - real accuracy and violation rate
    res = planner_out[("MATH (100 problems; 1.7B/4B/8B)", "maj")]
    Ts = sorted(res)
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
    for nm, st in [("laptop", "-o"), ("kinetics", ":s")]:
        axes[0].plot(Ts, [np.nanmean(res[T][nm]) for T in Ts], st, label=f"{nm}-aware" if nm == "laptop" else "Kinetics-style")
        axes[1].plot(Ts, [100 * np.nanmean(np.array(res[T][nm[:3] + "_over"], float)) for T in Ts], st)
    axes[0].set_xlabel("time budget per question (s)")
    axes[0].set_ylabel("accuracy (held-out)")
    axes[0].legend(fontsize=8)
    axes[1].set_xlabel("time budget per question (s)")
    axes[1].set_ylabel("% of plans that exceed budget")
    fig.suptitle("Planner evaluation on MATH (held-out halves, 200 splits)")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig6_planner.png"), dpi=200)
    print("Done. See outputs/summary_v3.md and fig4-fig6.")


if __name__ == "__main__":
    main()
