# End-to-end planner test on Vaibhav's M2 (8 GB), locked 18 Oct 2026 ~15:30 IST, before any run

Inputs: M2 probe only (89.1 GB/s; q4 increment ratio 7.10) + v2 cost model (locked 17 Oct 21:05)
+ accuracy estimates from the M5 Pro MATH runs (100 level-5 problems). Planner code: plan_m2.py.
Test problems: 20 HELD-OUT MATH-500 level-5 problems (level-5 #101-120, never used before).
Kinetics-style planner: same accuracy table, cost without weight-reading, calibrated to wall clock
by its median ratio (exactly as in analyze_v3.py; generous to it).

| per-problem budget T | laptop-aware pick (pred s) | Kinetics-style pick (pred s on M2) |
| 60 s  | 1.7B 2K x1 (41 s) | 4B 2K x1 (88 s) |
| 120 s | 4B 2K x1 (88 s)   | 4B 4K x1 (174 s) |
| 240 s | 4B 4K x1 (174 s)  | 4B 8K x1 (297 s)  -> bonus run, 5 problems, cliff risk |

Predicted mean decode seconds per problem on M2: 1.7B 2K x1 40.9 | 4B 2K x1 87.8 | 4B 4K x1 174.4 | 4B 8K x1 296.8
Expected accuracy (maj, from M5 Pro): 0.376 | 0.571 | 0.709 | 0.826

Hypotheses
H1  laptop-aware picks meet their budget (mean measured total time per problem <= T) at T=60 and T=120.
H2  Kinetics-style picks exceed their budget at T=60 and T=120.
H3  predicted mean time per config within 20% of measured (<=10% strong).
H4 (exploratory) bonus 4B 8K x1 shows the 8 GB memory cliff (measured >> predicted).
Accuracy on 20 problems is reported with intervals; it is expected to be noisy.
