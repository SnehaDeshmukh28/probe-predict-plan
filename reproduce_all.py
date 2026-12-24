"""
Regenerate every number and figure in the project from the saved raw results.
Run from this folder:  python reproduce_all.py
Needs: numpy, matplotlib, math-verify (pip install math-verify==0.9.0). No GPU or Mac needed.
Writes logs to outputs/logs/ and a combined report to outputs/RESULTS_ALL.md.
"""
import os, subprocess, sys, time

STEPS = [
    ("Main study: cost model, MATH accuracy, k-try costs (figs 1-3)", "analyze.py"),
    ("AIME + energy + planner evaluation (figs 4-6)", "analyze_v3.py"),
    ("Agree-and-stop early stopping (fig 7)", "early_stop.py"),
    ("MATH-500 (all 500) + GPQA-Diamond", "analyze_v4.py"),
    ("Run-to-run noise on the reference Mac", "noise_check.py"),
    ("Cross-device speed prediction (v1/v2/v2b vs baselines)", "device_transfer.py"),
    ("Planner picks derived from probes (M2 locked, M4 Pro derived)", "plan_m2.py devices/m2_8gb.json"),
    ("End-to-end planner test (M2 pre-registered, M4 Pro)", "analyze_e2e.py"),
    ("Device tables for Task 1", "analyze_devices.py"),
    ("Task 1 recheck: device-aware vs shortcuts (synthetic cliff points excluded)", "recheck_task1_nocliff.py"),
    ("Task 1 recheck: excluding only the 4B 8K cliff point on the M2", "recheck_task1_nocliff.py --m2-cliff-only"),
    ("Task 1 recheck: same with cliff points included", "recheck_task1.py"),
    ("Task 1 sanity checks", "recheck2.py"),
]
FILES = ["outputs/summary.md", "outputs/summary_v3.md", "outputs/early_stop.md", "outputs/device_transfer.md"]

def main():
    os.makedirs("outputs/logs", exist_ok=True)
    report = ["# All results, regenerated", f"_Generated {time.strftime('%Y-%m-%d %H:%M')}_\n"]
    for title, cmd in STEPS:
        print(f"== {title} ({cmd}) ...", flush=True)
        t0 = time.time()
        p = subprocess.run([sys.executable] + cmd.split(), capture_output=True, text=True)
        name = cmd.split()[0].replace(".py", "") + ("_m2cliffonly" if "--m2-cliff-only" in cmd else "")
        log = os.path.join("outputs/logs", name + ".log")
        open(log, "w").write(p.stdout + ("\n--- stderr ---\n" + p.stderr if p.returncode else ""))
        status = "ok" if p.returncode == 0 else f"FAILED (exit {p.returncode}), see {log}"
        print(f"   {status} in {time.time() - t0:.0f}s")
        out = "\n".join(l for l in p.stdout.splitlines() if "Warning" not in l)
        report += [f"\n## {title}\n`python {cmd}` - {status}\n", "```", out.strip()[-20000:], "```"]
    for f in FILES:
        if os.path.exists(f):
            report += [f"\n---\n# {f}\n", open(f).read()]
    open("outputs/RESULTS_ALL.md", "w").write("\n".join(report) + "\n")
    print("\nDone. See outputs/RESULTS_ALL.md")

if __name__ == "__main__":
    main()
