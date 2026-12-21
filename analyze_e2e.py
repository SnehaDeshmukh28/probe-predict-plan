import json, sys
import numpy as np
sys.path.insert(0, ".")
from analyze import fit_cost_model, read_jsonl, predict_ms
from analyze_v3 import calibrate
sys.path.insert(0, ".")
import importlib.util
spec = importlib.util.spec_from_file_location("ex", "experiment_v2.py")
# grading identical to the main study
from math_verify import parse as mv_parse, verify as mv_verify
import re
src = open("experiment_v2.py").read()
ns = {"re": re, "HAVE_MV": True, "mv_parse": mv_parse, "mv_verify": mv_verify}
exec(src[src.index("def normalize"):src.index("try:\n    from math_verify")], ns)
exec(src[src.index("def is_correct"):src.index("# ---------------------------------------------------------------- stages")], ns)
is_correct = ns["is_correct"]

ref = json.load(open("devices/reference_probe.json"))["probe"]
timing = read_jsonl("results_v2/timing.jsonl")
fits, _ = fit_cost_model(timing)
calib = calibrate(read_jsonl("results_v2/accuracy2.jsonl"), fits)
PRED = {"M2": {("1.7B",2048):40.9, ("4B",2048):87.8, ("4B",4096):174.4, ("4B",8192):296.8}}
EST_ACC = {("1.7B",2048):0.376, ("4B",2048):0.571, ("4B",4096):0.709, ("4B",8192):0.826}
q = lambda p, b: [x["ms"] for x in p["q4_matvec"] if x["batch"] == b][0]
rng = np.random.default_rng(0)
def ci(x):
    x=np.asarray(x,float); bs=[rng.choice(x,len(x)).mean() for _ in range(2000)]
    return np.percentile(bs,2.5), np.percentile(bs,97.5)
for f, name, probe_file in [("e2e/m2_8gb.jsonl","M2","devices/m2_8gb.json"),
                            ("e2e/m4pro_20c.jsonl","M4Pro","devices/m4pro_20c.json")]:
    r=[json.loads(l) for l in open(f) if l.strip()]
    runs=[x for x in r if x["type"]=="run"]
    tp=json.load(open(probe_file))["probe"]   # probe from the earlier kit run (the one used for locking)
    sa=ref["mem_bandwidth_gbs"]/tp["mem_bandwidth_gbs"]; sc=(q(tp,8)-q(tp,1))/(q(ref,8)-q(ref,1))
    print(f"\n===== {name} =====")
    print("config        n  real_total_s [95%CI]   real_decode_s  pred_s(locked)  err   per-problem pred err | acc [95%CI]  est_acc(M5)")
    for cfg in [("1.7B",2048),("4B",2048),("4B",4096),("4B",8192)]:
        R=[x for x in runs if (x["model"],x["budget"])==cfg]
        tot=[x["total_s"] for x in R]; dec=[x["decode_time"] for x in R]
        fit=fits[cfg[0]]; tf=np.array([fit[0]*sa, fit[1]*sc, fit[2]*sa])
        # locked-style prediction: mean over the 100 study problems (what the planner used)
        if name=="M2": pl=PRED["M2"][cfg]
        else:
            rows=[x for x in read_jsonl("results_v2/accuracy2.jsonl") if x["model"]==cfg[0]]
            pl=np.mean([predict_ms(tf,[min(L,cfg[1]) for L in x["lengths"][:1]],x["prompt_len"])*calib[cfg[0]]/1000 for x in rows]) if False else None
        # per-problem prediction from this run's actual lengths
        pp=[predict_ms(tf,x["lengths"],x["prompt_len"])*calib[cfg[0]]/1000 for x in R]
        pperr=np.mean(np.abs(np.array(pp)-np.array(dec))/np.array(dec))
        acc=[is_correct(x["preds"][0],x["answer"]) for x in R]
        lo,hi=ci(tot); alo,ahi=ci(acc)
        e = f"{100*(pl-np.mean(tot))/np.mean(tot):+5.1f}%" if pl else "  n/a"
        print(f"{cfg[0]:>4} {cfg[1]//1024}K x1  {len(R):>2}  {np.mean(tot):6.1f} [{lo:5.1f}-{hi:5.1f}]   {np.mean(dec):6.1f}   {pl if pl else float('nan'):8.1f}   {e}   {100*pperr:5.1f}%   | {np.mean(acc):.2f} [{alo:.2f}-{ahi:.2f}]  {EST_ACC[cfg]:.3f}")
        print("      forced:", sum(any(x['forced']) for x in R), " peak GB max:", max(x['peak_memory_gb'] for x in R), " max total s:", max(tot))
