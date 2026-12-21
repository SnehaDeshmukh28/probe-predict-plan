"""Lock planner picks for a target Mac from its probe only (v2 rule), before any end-to-end run."""
import json, sys, itertools
import numpy as np
sys.path.insert(0, ".")
from analyze import fit_cost_model, read_jsonl
from analyze_v3 import build, calibrate

tgt_file = sys.argv[1]
ref = json.load(open("devices/reference_probe.json"))["probe"]
tgt = json.load(open(tgt_file))
tp = tgt["probe"]
q = lambda p, b: [x["ms"] for x in p["q4_matvec"] if x["batch"] == b][0]
sa = ref["mem_bandwidth_gbs"] / tp["mem_bandwidth_gbs"]
sc = (q(tp, 8) - q(tp, 1)) / (q(ref, 8) - q(ref, 1))
sk = sa
ram = tgt["device"]["memory_gb"]
timing = read_jsonl("results_v2/timing.jsonl")
fits, _ = fit_cost_model(timing)
rows = read_jsonl("results_v2/accuracy2.jsonl")
models = ["1.7B", "4B"] + (["8B"] if ram > 16 else [])
calib = calibrate(rows, fits)
tfits = {m: np.array([fits[m][0] * sa, fits[m][1] * sc, fits[m][2] * sk]) for m in models}
W = {"1.7B": 0.97, "4B": 2.26, "8B": 4.61}
KVB = {"1.7B": 114688, "4B": 147456, "8B": 147456}
table = build([r for r in rows if r["model"] in models], tfits, calib, models, [2048, 4096, 8192], [1, 2, 4, 8])
feasible = {kk: W[kk[0]] + 1.5 * KVB[kk[0]] * kk[2] * (kk[1] + 200) / 1e9 <= 0.55 * ram for kk in table}
keys = [kk for kk in table if feasible[kk]]
est = {kk: (table[kk]["maj"].mean(), table[kk]["lap"].mean(), table[kk]["kin"].mean()) for kk in keys}
scale = np.median([est[kk][1] / est[kk][2] for kk in keys])
print(f"scales a x{sa:.2f} c x{sc:.2f} k x{sk:.2f}; Kinetics wall-clock scale {scale:.2f}")
print("config            maj   pred_s(laptop)  kinetics_s*scale  feasible")
for kk in sorted(table, key=lambda x: table[x]["lap"].mean()):
    print(f"{kk[0]:>4} {kk[1]//1024}K x{kk[2]}   {table[kk]['maj'].mean():.3f}  {table[kk]['lap'].mean():8.1f}  {table[kk]['kin'].mean()*scale:8.1f}   {feasible[kk]}")
picks = {}
for T in [20, 30, 45, 60, 90, 120, 180, 240]:
    lap = [kk for kk in keys if est[kk][1] <= T]
    kin = [kk for kk in keys if est[kk][2] * scale <= T]
    pl = max(lap, key=lambda x: est[x][0]) if lap else None
    pk = max(kin, key=lambda x: est[x][0]) if kin else None
    picks[T] = (pl, pk)
    f = lambda kk: f"{kk[0]} {kk[1]//1024}K x{kk[2]} (est {est[kk][0]:.2f}, {est[kk][1]:.0f}s)" if kk else "none"
    print(f"T={T:>3}s  laptop: {f(pl):34s} kinetics: {f(pk)}")
