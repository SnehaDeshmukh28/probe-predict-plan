# End-to-end planner test results (scored 20 Oct 2026 17:20 IST)
Prereg (M2) sha256 c04a797a... ; 20 held-out MATH-500 level-5 problems; all runs complete on both Macs.

## M2 8GB - pre-registered
| config | predicted s (locked) | measured mean total s [95% CI] | error | acc (held-out) | est. acc (M5 Pro) |
| 1.7B 2K x1 | 40.9 | 40.7 [38.2-43.7] | +0.4% | 0.40 [0.20-0.60] | 0.376 |
| 4B 2K x1 | 87.8 | 89.1 [83.0-96.3] | -1.5% | 0.60 [0.40-0.80] | 0.571 |
| 4B 4K x1 | 174.4 | 172.7 [148.7-197.9] | +1.0% | 0.70 [0.50-0.90] | 0.709 |
| 4B 8K x1 (bonus, n=5) | 296.8 | 252.0 [162.8-341.2] | +17.8% | 0.80 | 0.826 |
H1 laptop picks within budget: T=60 1.7B 2K (40.7 s) YES; T=120 4B 2K (89.1 s) YES; T=240 4B 4K (172.7 s) YES.
H2 Kinetics picks over budget: T=60 4B 2K 89.1 s (+48%) YES; T=120 4B 4K 172.7 s (+44%) YES; T=240 4B 8K 252 s (+5%, n=5, inconclusive).
H3 mean time within 20%: YES, within 2% for all three main configs (strong).
H4 8 GB memory cliff in real generation: NOT observed (252 s < predicted 297 s; peak 3.88 GB). The cliff seen in the
   synthetic speed test (8K prompt prefilled at once) does not appear when context grows gradually. Report honestly.
Caveat: per-problem decode-time error from actual lengths is ~22% on M2 (over-prediction of decode, offset by prefill +
   budget-forcing time in the total); mean-level total-time predictions are what the planner uses.

## M4 Pro - not pre-registered; predictions derived mechanically from the locked rules + its earlier probe
| config | predicted s | measured mean total s | error | acc |
| 1.7B 2K x1 | 12.5 | 13.8 | -9% | 0.35 |
| 4B 2K x1 | 27.9 | 29.2 | -4% | 0.70 |
| 4B 4K x1 | 55.8 | 55.3 | +1% | 0.70 |
| 4B 8K x1 (n=5) | 95.6 | 97.6 | -2% | 0.80 |
Planner contrasts covered: T=20 laptop 1.7B 2K (13.8 s, ok) vs Kinetics 4B 2K (29.2 s, over);
T=30/45 laptop 4B 2K (29.2 s, ok) vs Kinetics 4B 4K (55.3 s, over).

Accuracy on held-out problems matches the M5 Pro estimates within noise on both Macs.
