"""MATH-500 (100 earlier level-5 + 400 new, 4 tries) and GPQA-Diamond: accuracy, time, cost ratios."""
import itertools, json, re, sys
from collections import Counter
import numpy as np
from math_verify import parse as mv_parse, verify as mv_verify
from analyze import fit_cost_model, read_jsonl, predict_ms
from analyze_v3 import calibrate

src = open("experiment_v2.py").read()
ns = {"re": re, "HAVE_MV": True, "mv_parse": mv_parse, "mv_verify": mv_verify}
exec(src[src.index("def normalize"):src.index("try:\n    from math_verify")], ns)
exec(src[src.index("def is_correct"):src.index("# ---------------------------------------------------------------- stages")], ns)
is_correct, normalize = ns["is_correct"], ns["normalize"]

def letter(pred):
    if pred is None: return None
    m = re.search(r"\b([ABCD])\b", pred.replace("\\text{", " ").replace("(", " ").replace(")", " "))
    return m.group(1) if m else None

rng = np.random.default_rng(0)
def ci(x):
    x = np.asarray(x, float); bs = rng.choice(x, (2000, len(x))).mean(1)
    return np.percentile(bs, 2.5), np.percentile(bs, 97.5)

timing = read_jsonl("results_v2/timing.jsonl")
fits, _ = fit_cost_model(timing)
calib = calibrate(read_jsonl("results_v2/accuracy2.jsonl"), fits)
m500 = [json.loads(l) for l in open("benchmarks/math500_test.jsonl")]
levels = {x["unique_id"]: x["level"] for x in m500}

def rows_for(kind, model):
    if kind == "math":
        new = [r for r in read_jsonl("results_v4/math.jsonl") if r["model"] == model]
        old = [r for r in read_jsonl("results_v2/accuracy2.jsonl") if r["model"] == model]
        out = []
        for r in old:  # first 4 of 8 samples (i.i.d.)
            rr = dict(r); rr["lengths"] = r["lengths"][:4]
            rr["per_budget"] = {b: {"preds": v["preds"][:4]} for b, v in r["per_budget"].items()}
            rr["wall_time"] = None
            out.append(rr)
        return out + new
    return [r for r in read_jsonl("results_v4/gpqa.jsonl") if r["model"] == model]

def grade(kind, r, b):
    preds = r["per_budget"][str(b)]["preds"]
    if kind == "math":
        c = [is_correct(p, r["answer"]) for p in preds]; keys = [normalize(p) if p else None for p in preds]
    else:
        keys = [letter(p) for p in preds]; c = [k == r["answer"] for k in keys]
    return c, keys

def metrics(c, keys, k):
    subs = list(itertools.combinations(range(len(c)), k)); maj = cov = 0.0
    for S in subs:
        cs = [c[i] for i in S]; ks = [keys[i] for i in S]
        cov += any(cs)
        v = Counter(x for x in ks if x)
        if v:
            best = v.most_common(1)[0][1]; win = [x for x, m in v.items() if m == best]
            maj += sum(any(cs[j] for j in range(k) if ks[j] == w) for w in win) / len(win)
    return maj / len(subs), cov / len(subs)

def main():
    out = {}
    for kind in ["math", "gpqa"]:
        print(f"\n######## {kind.upper()} ########")
        for model in ["1.7B", "4B"]:
            R = rows_for(kind, model)
            for b in [2048, 4096, 8192]:
                per = {k: [] for k in (1, 2, 4)}; covs = {k: [] for k in (1, 2, 4)}; lap = {k: [] for k in (1, 2, 4)}; kin = {k: [] for k in (1, 2, 4)}
                lv = []
                for r in R:
                    c, keys = grade(kind, r, b)
                    lens = [min(L, b) for L in r["lengths"]]
                    for k in (1, 2, 4):
                        m_, c_ = metrics(c, keys, k); per[k].append(m_); covs[k].append(c_)
                        subs = list(itertools.combinations(range(4), k))
                        lap[k].append(np.mean([predict_ms(fits[model], [lens[i] for i in S], r["prompt_len"]) for S in subs]) * calib[model] / 1000)
                        kin[k].append(np.mean([predict_ms(fits[model], [lens[i] for i in S], r["prompt_len"], False) for S in subs]) * calib[model] / 1000)
                    if kind == "math": lv.append(levels[r["id"]])
                out[(kind, model, b)] = dict(maj=per, cov=covs, lap=lap, kin=kin, lv=lv)
                p1 = np.mean(per[1]); lo, hi = ci(per[1])
                print(f"{model:>4} {b//1024}K | n={len(R)} 1try {p1:.3f} [{lo:.3f}-{hi:.3f}] | maj@4 {np.mean(per[4]):.3f} | cov@4 {np.mean(covs[4]):.3f} "
                      f"| laptop s x1 {np.mean(lap[1]):5.0f} x4 {np.mean(lap[4]):5.0f} (x{np.mean(lap[4])/np.mean(lap[1]):.2f}; Kinetics x{np.mean(kin[4])/np.mean(kin[1]):.2f})")
            if kind == "math":
                d = out[(kind, model, 8192)]
                for L in range(1, 6):
                    idx = [i for i, l in enumerate(d["lv"]) if l == L]
                    print(f"      level {L}: n={len(idx)} 1try@8K {np.mean([d['maj'][1][i] for i in idx]):.3f}")
        # measured vs predicted time on the new runs (model check)
        for model in ["1.7B", "4B"]:
            R = [r for r in read_jsonl(f"results_v4/{kind}.jsonl") if r["model"] == model]
            pr = sum(predict_ms(fits[model], r["lengths"], r["prompt_len"]) / 1000 for r in R)
            me = sum(r["decode_time"] for r in R)
            per_err = np.mean([abs(predict_ms(fits[model], r["lengths"], r["prompt_len"]) / 1000 * calib[model] - r["decode_time"]) / r["decode_time"] for r in R])
            print(f"   cost model check {kind} {model}: measured/predicted {me/pr:.2f} (old calib {calib[model]:.2f}); per-problem error with old calib {100*per_err:.1f}%")
    import pickle; pickle.dump(out, open("outputs/v4_table.pkl", "wb"))


if __name__ == "__main__":
    main()
