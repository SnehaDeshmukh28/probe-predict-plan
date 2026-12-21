import json, numpy as np
from analyze_devices import build_table, scales, fits, calib
from recheck_task1_nocliff import times_with, own_fit, FILES
T = build_table("math", ["1.7B", "4B"], [1, 2, 4], [2048, 4096, 8192])
ref_t = times_with(T, {m: fits[m] for m in ["1.7B", "4B"]})
for dn, fn in FILES.items():
    d = json.load(open("devices/" + fn))
    EXC = {("4B", 8192, 1), ("1.7B", 4096, 4)} if "8GB" in dn else set()
    have = ["1.7B", "4B"]
    pts = {m: [r for r in d["timing"] if r["model"] == m and (r["model"], r["context_tokens"], r["batch"]) not in EXC] for m in have}
    truth = times_with(T, {m: own_fit(pts[m]) for m in have})
    sa, sc = scales(d["probe"])
    probe = times_with(T, {m: np.array([fits[m][0]*sa, fits[m][1]*sc, fits[m][2]*sa]) for m in have})
    # own-fit quality on its points
    fq = {m: np.mean([abs(own_fit(pts[m]) @ [1, r["batch"], r["batch"]*r["context_tokens"]/1000] - r["ms_per_step"]) / r["ms_per_step"] for r in pts[m]]) for m in have}
    err = np.mean([abs(probe[c]-truth[c])/truth[c] for c in truth]); bias = np.mean([(probe[c]-truth[c])/truth[c] for c in truth])
    r1 = np.mean([truth[c]/ref_t[c] for c in truth if c[2]==1]); r4 = np.mean([truth[c]/ref_t[c] for c in truth if c[2]==4])
    print(f"{dn:>11}: own-fit error 1.7B {100*fq['1.7B']:.1f}% 4B {100*fq['4B']:.1f}% (points {len(pts['1.7B'])},{len(pts['4B'])}, max ctx 4B {max(r['context_tokens'] for r in pts['4B'])}) | "
          f"probe vs truth on MATH configs: mean |err| {100*err:.1f}%, bias {100*bias:+.1f}% | slowdown x1 {r1:.2f} vs x4 {r4:.2f}")
