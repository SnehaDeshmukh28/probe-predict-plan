"""Recheck of Task 1 with each Mac's OWN measured speed data as ground truth."""
import itertools, json, pickle, sys
import numpy as np
from analyze import fit_cost_model, read_jsonl, predict_ms
from analyze_v3 import calibrate
import analyze_v4 as V
from analyze_devices import build_table, DEV, scales, fits, calib, W, KVB

FILES = {"M5 Pro 16c": "m5pro_16c.json", "M4 Pro": "m4pro_20c.json",
         "M2 8GB": "m2_8gb.json", "M1 8GB": "m1_8gb_averaged.json"}
ref_probe = json.load(open("devices/reference_probe.json"))["probe"]

# The two excluded 8 GB settings: 4B at 8K x1 (synthetic memory cliff, absent in real generation, see
# prereg/RESULTS_e2e.md H4) and 1.7B at 4K x4 (anomalous on the M1: 139 ms vs 49 ms at 4K x2).
M2_CLIFF_ONLY = "--m2-cliff-only" in sys.argv

def own_fit(rows):
    X = np.array([[1, r["batch"], r["batch"] * r["context_tokens"] / 1000] for r in rows]); y = np.array([r["ms_per_step"] for r in rows])
    return np.linalg.lstsq(X, y, rcond=None)[0]

def times_with(T, coef_by_model):
    out = {}
    for (m, b, k), d in T.items():
        if m not in coef_by_model: continue
        f = coef_by_model[m]
        out[(m, b, k)] = float(np.mean([np.mean([predict_ms(f, [min(r["lengths"][i], b) for i in S], r["prompt_len"]) for S in d["subs"]]) * calib[m] / 1000 for r in d["R"]]))
    return out

def pick(acc, tm, ok, T):
    c = [x for x in ok if x in tm and tm[x] <= T]
    return max(c, key=lambda x: acc[x]) if c else None

def main():
    report = []
    for kind, models, ks in [("math", ["1.7B", "4B"], [1, 2, 4]), ("gpqa", ["1.7B", "4B"], [1, 2, 4]), ("hard100", ["1.7B", "4B", "8B"], [1, 2, 4, 8])]:
        T = build_table(kind, models, ks, [2048, 4096, 8192])
        acc = {c: v["acc"] for c, v in T.items()}
        ref_t = times_with(T, {m: fits[m] for m in models})
        print(f"\n########## {kind} ##########")
        for dn, fn in FILES.items():
            d = json.load(open("devices/" + fn)); ram = d["device"]["memory_gb"]
            have = {m for m in models if sum(r["model"] == m for r in d["timing"]) >= 6}
            EXC = {("4B", 8192, 1), ("1.7B", 4096, 4)} if "8GB" in dn else set()
            if M2_CLIFF_ONLY and dn == "M2 8GB":   # sensitivity check: on the M2 only the 4B 8K point shows the cliff
                EXC = {("4B", 8192, 1)}
            truth = times_with(T, {m: own_fit([r for r in d["timing"] if r["model"] == m and (r["model"], r["context_tokens"], r["batch"]) not in EXC]) for m in have})
            sa, sc = scales(d["probe"])
            probe_t = times_with(T, {m: np.array([fits[m][0] * sa, fits[m][1] * sc, fits[m][2] * sa]) for m in have})
            s1 = np.mean([truth[(m, 4096, 1)] / ref_t[(m, 4096, 1)] for m in have])     # one measured speed number
            s_bw = ref_probe["mem_bandwidth_gbs"] / d["probe"]["mem_bandwidth_gbs"]       # spec-style bandwidth number
            ok = [c for c in truth if W[c[0]] + 1.5 * KVB[c[0]] * c[2] * (c[1] + 200) / 1e9 <= 0.55 * ram]
            # 1) ordering stability: fraction of config pairs whose (true) time order differs from the reference order
            pairs = list(itertools.combinations(ok, 2))
            flips = sum((truth[a] - truth[b]) * (ref_t[a] - ref_t[b]) < 0 for a, b in pairs) / len(pairs)
            # 2) dense budget grid
            Ts = np.geomspace(min(truth[c] for c in ok) * 1.01, max(truth[c] for c in ok) * 1.2, 60)
            res = {}
            for name, est in [("probe(v2)", probe_t), ("1 measured speed factor", {c: ref_t[c] * s1 for c in ok}),
                              ("bandwidth-only factor", {c: ref_t[c] * s_bw for c in ok}), ("reference Mac's times", ref_t)]:
                differ = over = 0; regret = []
                for Tb in Ts:
                    best = pick(acc, truth, ok, Tb); p = pick(acc, est, ok, Tb)
                    if best is None: continue
                    if p is None: regret.append(acc[best]); differ += 1; continue
                    differ += p != best
                    if truth[p] > Tb: over += 1; regret.append(acc[best])   # over budget = fails
                    else: regret.append(acc[best] - acc[p])
                n = len(regret); res[name] = (differ / n, over / n, np.mean(regret))
            print(f"{dn:>11}: true-time order flips vs ref {100*flips:4.1f}% of pairs | factor(1 measurement) {s1:.2f}, bandwidth {s_bw:.2f}")
            for name, (df, ov, rg) in res.items():
                print(f"      {name:26s} picks differ from truth {100*df:5.1f}% | over budget {100*ov:5.1f}% | mean loss {100*rg:5.2f} pts (over-budget counted as total loss)")


if __name__ == "__main__":
    main()
