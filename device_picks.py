import pickle, numpy as np
D = pickle.load(open("outputs/device_tables.pkl", "rb"))
lab = lambda c: f"{c[0]} {c[1]//1024}K x{c[2]}"
for kind in ["math", "gpqa", "hard100"]:
    acc, dev = D[kind]
    print(f"\n################ {kind} ################")
    ref_tm = dev["M5 Pro 20c (ref)"][0]
    for dn, (tm, feas, sa, sc) in dev.items():
        ok = [c for c in acc if feas[c]]
        # Pareto frontier
        fr = []; best = -1
        for c in sorted(ok, key=lambda c: tm[c]):
            if acc[c] > best + 1e-9: fr.append(c); best = acc[c]
        ratio4 = np.median([tm[(m, b, 4)] / tm[(m, b, 1)] for (m, b, k) in acc if k == 1 and (m, b, 4) in acc])
        print(f"\n{dn}: a x{sa:.2f}, per-try x{sc:.2f} (per-try/bandwidth {sc/sa:.2f}); median cost of 4 tries vs 1: {ratio4:.2f}x")
        print("  frontier: " + " -> ".join(f"{lab(c)} ({acc[c]:.3f}, {tm[c]:.0f}s)" for c in fr))
        print("  votes on frontier: " + (", ".join(lab(c) for c in fr if c[2] > 1) or "none"))
    # transfer test: single speed factor heuristic vs full model
    print("\n  Single-speed-factor heuristic (ref times x one factor = ratio of 1-try 4K times) vs device-aware picks:")
    for dn, (tm, feas, sa, sc) in dev.items():
        if "ref" in dn: continue
        ok = [c for c in acc if feas[c]]
        mref = ("4B" if "4B" in [c[0] for c in acc] else "1.7B")
        s = np.mean([tm[(m, 4096, 1)] / ref_tm[(m, 4096, 1)] for m in {c[0] for c in acc}])
        Ts = np.quantile([tm[c] for c in ok], [0.1, 0.25, 0.4, 0.55, 0.7, 0.85])
        viol = loss = differ = 0; n = 0
        for T in Ts:
            da = [c for c in ok if tm[c] <= T]
            he = [c for c in ok if ref_tm[c] * s <= T]
            if not da or not he: continue
            pa = max(da, key=lambda c: acc[c]); ph = max(he, key=lambda c: acc[c])
            n += 1; differ += pa != ph; viol += tm[ph] > T; loss += acc[pa] - acc[ph] if tm[ph] <= T else 0
            print(f"    {dn:>10} T={T:5.0f}s  device-aware: {lab(pa):12s} ({acc[pa]:.3f},{tm[pa]:.0f}s) | 1-factor: {lab(ph):12s} ({acc[ph]:.3f}, real {tm[ph]:.0f}s{' OVER' if tm[ph]>T else ''})")
        print(f"    {dn}: factor {s:.2f}; picks differ {differ}/{n}, heuristic over budget {viol}/{n}")
