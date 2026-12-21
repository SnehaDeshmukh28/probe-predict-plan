# Reproducing every number

    pip install numpy matplotlib math-verify==0.9.0
    python reproduce_all.py        # ~3 minutes on a laptop CPU; no Mac/GPU needed

Writes `outputs/RESULTS_ALL.md` (all tables + logs), `outputs/summary*.md`, `outputs/device_transfer.md`,
and figures `outputs/fig1..fig7*.png`.

## Data
- `results_v2/` main M5 Pro study: speed timing (11 setups) + MATH hard-100 accuracy (8 tries, 2K/4K/8K budgets)
- `results_v3/` AIME 2024+2025 (60) + chip power log
- `results_v4/` MATH-500 remaining 400 + GPQA-Diamond predictions (no question text) + noise repeat
- `devices/` 2-minute probes + speed tests from 5 Macs (reference M5 Pro, M5 Pro 16c, M4 Pro, M2 8GB, M1 8GB)
- `e2e/` end-to-end planner runs on the M2 (pre-registered) and M4 Pro, on 20 held-out MATH-500 problems
- `prereg/` pre-registration files (locked rules and predictions, with timestamps)
- `benchmarks/math500_test.jsonl` MATH-500 (from openai/prm800k). GPQA questions are NOT included (authors' request).

## Notes
- `outputs/summary_v3.md` regenerated here supersedes an older copy from 8 Oct 2026 that was produced before the
  code/data updates of 9-12 Oct (its planner table differs; see below).
