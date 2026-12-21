"""Figures for the paper (vector PDF). Run after reproduce_all.py:  python make_paper_figures.py"""
import json, pickle
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from analyze import read_jsonl

BLUE, ORANGE, AQUA, YELLOW, MAGENTA = "#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4"
INK, MUTED, GRID = "#1f1f1e", "#6b6a63", "#e4e3dc"
plt.rcParams.update({"font.family": "serif", "font.size": 8.5, "axes.titlesize": 9, "axes.labelsize": 8.5,
                     "axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
                     "pdf.fonttype": 42, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6})
OUT = "paper/figs/"
rng = np.random.default_rng(0)
def ci(x):
    x = np.asarray(x, float); bs = rng.choice(x, (4000, len(x))).mean(1); return np.percentile(bs, [2.5, 97.5])

# ---------------- Fig 1: end-to-end on the unseen M2
runs = [r for r in read_jsonl("e2e/m2_8gb.jsonl") if r["type"] == "run"]
pred = {("1.7B", 2048): 40.9, ("4B", 2048): 87.8, ("4B", 4096): 174.4}   # locked before the run (prereg/)
def stats(cfg):
    x = [r["total_s"] for r in runs if (r["model"], r["budget"]) == cfg]; return np.mean(x), ci(x)
fig, axes = plt.subplots(1, 2, figsize=(5.5, 2.5), sharey=True)
for ax, T, ours, kin in [(axes[0], 60, ("1.7B", 2048), ("4B", 2048)), (axes[1], 120, ("4B", 2048), ("4B", 4096))]:
    for i, (cfg, col, name) in enumerate([(ours, BLUE, "Ours"), (kin, ORANGE, "Kinetics-style")]):
        m, (lo, hi) = stats(cfg)
        ax.bar(i, m, width=0.55, color=col, alpha=0.85, zorder=2)
        ax.errorbar(i, m, yerr=[[m - lo], [hi - m]], color=INK, lw=0.9, capsize=3, zorder=3)
        ax.scatter(i, pred[cfg], marker="D", s=22, facecolor="white", edgecolor=INK, lw=0.9, zorder=4,
                   label="predicted (locked)" if (T == 60 and i == 0) else None)
        over = 100 * (m - T) / T
        ax.text(i + 0.33, m, f"{m:.0f} s" + (f"\n{over:+.1f}%" if m > T else ""), ha="left", va="center", fontsize=7.5, color=INK)
        ax.text(i, -0.12, f"{name}\n{cfg[0]}, {cfg[1]//1024}K thinking", transform=ax.get_xaxis_transform(), ha="center", va="top", fontsize=7, color=INK)
    ax.axhline(T, color=INK, ls="--", lw=0.9, zorder=1)
    ax.text(-0.55, T + 4, f"limit {T} s", ha="left", va="bottom", fontsize=7.5, color=INK)
    ax.set_xticks([]); ax.set_xlim(-0.6, 1.75); ax.set_title(f"Time limit {T} s per problem")
axes[0].set_ylabel("Real time per problem (s)"); axes[0].set_ylim(0, 230)
axes[0].legend(loc="upper left", fontsize=7)
fig.subplots_adjust(bottom=0.27, wspace=0.12)
fig.savefig(OUT + "fig1_e2e.pdf", bbox_inches="tight"); plt.close(fig)

# ---------------- Fig 2: cost of k tries (M5 Pro, measured MATH lengths, 8K budget)
ratios = {"0.6B": [1, 1.73, 3.18, 6.06], "1.7B": [1, 1.49, 2.43, 4.29], "4B": [1, 1.37, 2.06, 3.42],
          "8B": [1, 1.31, 1.88, 2.99], "14B": [1, 1.29, 1.84, 2.91]}   # outputs/summary.md, section 4
k = [1, 2, 4, 8]
fig, ax = plt.subplots(figsize=(2.7, 2.3))
ax.plot(k, k, color=MUTED, ls="--", lw=1.2, label="Kinetics-style ($k\\times$)")
for (m, r), c in zip(ratios.items(), [MAGENTA, BLUE, ORANGE, AQUA, YELLOW]):
    ax.plot(k, r, color=c, lw=1.8, marker="o", ms=3.5, label=f"Qwen3-{m}")
ax.set_xscale("log", base=2); ax.set_yscale("log", base=2); ax.set_xticks(k); ax.set_xticklabels(k)
ax.set_yticks([1, 2, 4, 8]); ax.set_yticklabels(["1x", "2x", "4x", "8x"])
ax.set_xlabel("Parallel tries $k$"); ax.set_ylabel("Laptop time vs. 1 try")
ax.legend(fontsize=6.5, loc="upper left")
fig.savefig(OUT + "fig2_ktries.pdf", bbox_inches="tight"); plt.close(fig)

# ---------------- Fig 3: equal-time view, MATH-500 and GPQA (M5 Pro)
V = pickle.load(open("outputs/v4_table.pkl", "rb"))
fig, axes = plt.subplots(1, 2, figsize=(5.5, 2.4))
for ax, kind, title in [(axes[0], "math", "MATH-500 (n=500)"), (axes[1], "gpqa", "GPQA-Diamond (n=198)")]:
    for model, col in [("1.7B", BLUE), ("4B", ORANGE)]:
        for b, mk in [(2048, "o"), (4096, "s"), (8192, "^")]:
            d = V[(kind, model, b)]
            xs = [np.mean(d["lap"][kk]) for kk in (1, 2, 4)]; ys = [np.mean(d["maj"][kk]) for kk in (1, 2, 4)]
            ax.plot(xs, ys, color=col, lw=1.1, alpha=0.9)
            ax.scatter(xs[0], ys[0], marker=mk, s=26, color=col, zorder=3)
            ax.scatter(xs[1:], ys[1:], marker=mk, s=20, facecolor="white", edgecolor=col, lw=1, zorder=3)
            ax.scatter(xs[2], np.mean(d["cov"][4]), marker=mk, s=14, color=col, alpha=0.35, zorder=2)
    ax.set_xscale("log"); ax.set_title(title); ax.set_xlabel("Laptop seconds per question (log)")
    if kind == "gpqa": ax.axhline(0.25, color=MUTED, lw=0.8, ls=":"); ax.text(9, 0.255, "chance", fontsize=6.5, color=MUTED)
axes[0].set_ylabel("Accuracy")
from matplotlib.lines import Line2D
h = [Line2D([], [], color=BLUE, lw=1.5, label="Qwen3-1.7B"), Line2D([], [], color=ORANGE, lw=1.5, label="Qwen3-4B"),
     Line2D([], [], marker="o", color=INK, ls="", ms=4, label="1 try"), Line2D([], [], marker="o", mfc="white", mec=INK, ls="", ms=4, label="2 / 4 tries, vote"),
     Line2D([], [], marker="o", color=INK, alpha=0.35, ls="", ms=3.5, label="best of 4 (perfect checker)"),
     Line2D([], [], marker="o", color=MUTED, ls="", ms=4, label="2K"), Line2D([], [], marker="s", color=MUTED, ls="", ms=4, label="4K"), Line2D([], [], marker="^", color=MUTED, ls="", ms=4, label="8K thinking")]
fig.legend(handles=h, loc="lower center", ncol=4, fontsize=6.5, bbox_to_anchor=(0.5, -0.12))
fig.subplots_adjust(wspace=0.22, bottom=0.25)
fig.savefig(OUT + "fig3_equal_time.pdf", bbox_inches="tight"); plt.close(fig)

# ---------------- Fig 4: cross-device prediction error
rows = [("M4 Pro\n(unseen)", 50.7, 7.7, 18.3, 30.6), ("M2 8GB\n(unseen)", 24.5, 18.8, 76.0, 40.5),
        ("M5 Pro 16c\n(unseen)", 6.6, 7.5, 6.2, 25.7), ("M1 8GB\n(v2 fitted here)", 24.8, 17.6, 84.3, 35.0)]   # outputs/device_transfer.md
fig, ax = plt.subplots(figsize=(5.5, 2.1))
x = np.arange(len(rows)); w = 0.2
for j, (lab, col) in enumerate([("Probe v2 (ours, locked)", BLUE), ("Probe v1 (raw TFLOPS)", ORANGE), ("Bandwidth roofline", AQUA), ("Assume reference speed", "#b8b7ae")]):
    vals = [r[{0: 2, 1: 1, 2: 4, 3: 3}[j]] for r in rows]
    ax.bar(x + (j - 1.5) * w, vals, width=w - 0.02, color=col, label=lab, zorder=2)
    if j == 0:
        for xi, v in zip(x, vals): ax.text(xi + (j - 1.5) * w, v + 1.5, f"{v:.1f}", ha="center", fontsize=6.5, color=INK)
ax.set_xticks(x); ax.set_xticklabels([r[0] for r in rows], fontsize=7.5); ax.set_ylabel("Mean abs. error (%)")
ax.legend(fontsize=6.5, ncol=2, loc="upper center"); ax.set_ylim(0, 95)
fig.savefig(OUT + "fig4_devices.pdf", bbox_inches="tight"); plt.close(fig)
print("figures written")
