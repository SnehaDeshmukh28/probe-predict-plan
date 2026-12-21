"""Task 1: does the best setup depend on the Mac? Device-specific time predictions (v2 rule) x device-independent accuracy."""
import itertools, json, pickle, re, sys
import numpy as np
from analyze import fit_cost_model, read_jsonl, predict_ms
from analyze_v3 import calibrate
import analyze_v4 as V  # reuses grading + rows_for (prints its own summary; silence below)

DEV = {  # name: (probe file, RAM GB)
    "M5 Pro 20c (ref)": "devices/reference_probe.json",
    "M5 Pro 16c": "devices/m5pro_16c.json",
    "M4 Pro": "devices/m4pro_20c.json",
    "M2 8GB": "devices/m2_8gb.json",
    "M1 8GB": "devices/m1_8gb.json",
}
ref = json.load(open(DEV["M5 Pro 20c (ref)"]))["probe"]
q = lambda p, b: [x["ms"] for x in p["q4_matvec"] if x["batch"] == b][0]
def scales(p):
    return ref["mem_bandwidth_gbs"] / p["mem_bandwidth_gbs"], (q(p, 8) - q(p, 1)) / (q(ref, 8) - q(ref, 1))
timing = read_jsonl("results_v2/timing.jsonl")
fits, _ = fit_cost_model(timing)
calib = calibrate(read_jsonl("results_v2/accuracy2.jsonl"), fits)
W = {"1.7B": 0.97, "4B": 2.26, "8B": 4.61}; KVB = {"1.7B": 114688, "4B": 147456, "8B": 147456}

def build_table(kind, models, ks, budgets):
    """per config: acc (maj), per-problem lengths for timing."""
    T = {}
    for m in models:
        R = V.rows_for(kind, m) if kind in ("math", "gpqa") else [r for r in read_jsonl("results_v2/accuracy2.jsonl") if r["model"] == m]
        nt = len(R[0]["lengths"])
        for b in budgets:
            graded = [V.grade("math" if kind == "hard100" else kind, r, b) for r in R]
            for k in ks:
                if k > nt: continue
                acc = np.mean([V.metrics(c, keys, k)[0] for c, keys in graded])
                subs = list(itertools.combinations(range(nt), k))
                T[(m, b, k)] = dict(acc=acc, R=R, subs=subs)
    return T

def device_times(T, sa, sc):
    out = {}
    for (m, b, k), d in T.items():
        f = np.array([fits[m][0] * sa, fits[m][1] * sc, fits[m][2] * sa])
        tt = [np.mean([predict_ms(f, [min(r["lengths"][i], b) for i in S], r["prompt_len"]) for S in d["subs"]]) * calib[m] / 1000 for r in d["R"]]
        out[(m, b, k)] = float(np.mean(tt))
    return out

def lab(c): return f"{c[0]} {c[1]//1024}K x{c[2]}"

def main():
    results = {}
    for kind, models, ks in [("math", ["1.7B", "4B"], [1, 2, 4]), ("gpqa", ["1.7B", "4B"], [1, 2, 4]), ("hard100", ["1.7B", "4B", "8B"], [1, 2, 4, 8])]:
        T = build_table(kind, models, ks, [2048, 4096, 8192])
        times = {}
        for dn, f in DEV.items():
            d = json.load(open(f)); sa, sc = scales(d["probe"]); ram = d["device"]["memory_gb"]
            tm = device_times(T, sa, sc)
            feas = {c: W[c[0]] + 1.5 * KVB[c[0]] * c[2] * (c[1] + 200) / 1e9 <= 0.55 * ram for c in T}
            times[dn] = (tm, feas, sa, sc)
        results[kind] = (T, times)
    pickle.dump({k: ({c: v["acc"] for c, v in T.items()}, {dn: (tm, feas, sa, sc) for dn, (tm, feas, sa, sc) in times.items()}) for k, (T, times) in results.items()},
                open("outputs/device_tables.pkl", "wb"))
    print("saved")


if __name__ == "__main__":
    main()
