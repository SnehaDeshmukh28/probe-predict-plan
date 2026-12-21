"""Run-to-run noise on the reference Mac: repeat timing (days later) vs original timing."""
import json, numpy as np
from analyze import read_jsonl
orig = {(r["model"], r["context_tokens"], r["batch"]): r["ms_per_step"] for r in read_jsonl("results_v2/timing.jsonl")}
d = [100 * (r["ms_per_step"] - orig[k]) / orig[k] for r in read_jsonl("results_v4/timing_repeat.jsonl")
     if (k := (r["model"], r["context_tokens"], r["batch"])) in orig]
print(f"Repeat vs original timing on the M5 Pro: n={len(d)}, mean |diff| {np.mean(np.abs(d)):.1f}%, "
      f"median {np.median(np.abs(d)):.1f}%, max {np.max(np.abs(d)):.1f}%, mean signed {np.mean(d):+.1f}%")
