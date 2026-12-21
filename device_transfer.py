"""Cross-device speed prediction: locked rules v1/v2/v2b vs baselines, on every friend's Mac."""
import json
import numpy as np
from analyze import read_jsonl

ref = json.load(open("devices/reference_probe.json"))["probe"]
ref_t = read_jsonl("results_v2/timing.jsonl")
DEVICES = [("M1 8GB (first run, prereg v1)", "devices/m1_8gb.json", "v1 prereg; v2/v2b in-sample"),
           ("M1 8GB (avg of 2 runs)", "devices/m1_8gb_averaged.json", "v2/v2b in-sample"),
           ("M5 Pro 16-core", "devices/m5pro_16c.json", "v2 prereg"),
           ("M4 Pro 20-core", "devices/m4pro_20c.json", "rules locked before data"),
           ("M2 8GB", "devices/m2_8gb.json", "rules locked before data")]
q = lambda p, b: [x["ms"] for x in p["q4_matvec"] if x["batch"] == b][0]

def fit(rows):
    X = np.array([[1, r["batch"], r["batch"] * r["context_tokens"] / 1000] for r in rows]); y = np.array([r["ms_per_step"] for r in rows])
    return np.linalg.lstsq(X, y, rcond=None)[0]

lines = ["| Mac | status | points | v1 | v2 (primary) | v2b | same-speed baseline | bandwidth roofline |", "|---|---|---|---|---|---|---|---|"]
for name, f, status in DEVICES:
    t = json.load(open(f)); tp = t["probe"]
    bw = ref["mem_bandwidth_gbs"] / tp["mem_bandwidth_gbs"]; tf = ref["fp16_matmul_tflops"] / tp["fp16_matmul_tflops"]
    qi = (q(tp, 8) - q(tp, 1)) / (q(ref, 8) - q(ref, 1)); q1 = q(tp, 1) / q(ref, 1)
    V = {"v1": (bw, tf, bw), "v2": (bw, qi, bw), "v2b": (q1, qi, bw), "same": (1, 1, 1)}
    errs = {k: [] for k in list(V) + ["roof"]}
    for r in t["timing"]:
        a, c, k = fit([x for x in ref_t if x["model"] == r["model"]])
        for name_v, (sa, sc, sk) in V.items():
            p = a * sa + c * sc * r["batch"] + k * sk * r["batch"] * r["context_tokens"] / 1000
            errs[name_v].append(abs(p - r["ms_per_step"]) / r["ms_per_step"])
        roof = (r["weights_gb"] * 1e9 + r["batch"] * r["context_tokens"] * r["kv_bytes_per_token"]) / (tp["mem_bandwidth_gbs"] * 1e9) * 1000
        errs["roof"].append(abs(roof - r["ms_per_step"]) / r["ms_per_step"])
    m = {k: 100 * np.mean(v) for k, v in errs.items()}
    lines.append(f"| {name} | {status} | {len(t['timing'])} | {m['v1']:.1f}% | {m['v2']:.1f}% | {m['v2b']:.1f}% | {m['same']:.1f}% | {m['roof']:.1f}% |")
# 8-vs-1 try cost on every Mac
lines += ["", "Cost of 8 tries vs 1 (measured): " + "; ".join(
    f"{n.split(' (')[0]}: " + ", ".join(f"{r1['model']}@{r1['context_tokens']//1024}K {r8['ms_per_step']/r1['ms_per_step']:.2f}x"
        for r1 in json.load(open(f))["timing"] if r1["batch"] == 1
        for r8 in json.load(open(f))["timing"] if r8["batch"] == 8 and r8["model"] == r1["model"] and r8["context_tokens"] == r1["context_tokens"])
    for n, f, _ in DEVICES if "avg" not in n)]
open("outputs/device_transfer.md", "w").write("# Cross-device speed prediction (mean absolute error per measured setting)\n\n" + "\n".join(lines) + "\n")
print("\n".join(lines))
