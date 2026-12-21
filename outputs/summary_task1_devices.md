# Task 1 (RECHECKED, 22 Oct 2026): does the best setup depend on the Mac?

## Correction to the first version
The first version compared the probe's predictions with a "one speed factor" shortcut derived from those same
predictions, at only 6 time budgets. That made the shortcut look as good as the probe. The recheck uses each Mac's OWN
measured speed data (its speed-test runs, fitted with the same cost-model form) as ground truth, 60 time budgets per
Mac, and counts a pick that goes over budget as a failure. The 2 synthetic "memory cliff" points on the 8 GB Macs are
excluded from their ground truth (the end-to-end test showed the cliff does not occur in real use); including them
changes the 8 GB numbers but not the conclusions (raw outputs: recheck_task1_raw.txt, recheck_task1_nocliff_raw.txt).

## 1. The order of setups by speed DOES change between Macs
Share of setup pairs whose time order differs from the reference M5 Pro:
| Mac | MATH-500 | GPQA | hard-100 (with 8B) |
| M5 Pro 16c | 2.6% | 2.0% | 2.3% |
| M4 Pro | 3.9% | 5.2% | 3.4% |
| M2 8GB | 13.2% | 11.0% | 9.5% |
| M1 8GB | 14.3% | 8.8% | 10.5% |
Small on Pro chips, clearly larger on 8 GB base chips (tries and long contexts cost relatively more there).

## 2. One speed number is NOT enough; it often blows the time budget
Share of time budgets where the chosen setup really exceeds the budget [mean accuracy loss vs best possible, points;
over-budget counted as total loss]:
| Mac | task | probe (v2) | 1 speed number measured on that Mac | bandwidth-only number | reference Mac's times |
| M5 Pro 16c | MATH | 0% [2.6] | 3% [4.2] | 2% [2.6] | 12% [9.5] |
| M5 Pro 16c | GPQA | 0% [1.3] | 10% [4.4] | 5% [2.5] | 12% [4.5] |
| M4 Pro | MATH | 2% [10.1] | 18% [20.3] | 12% [16.1] | 28% [25.9] |
| M4 Pro | GPQA | 3% [3.9] | 30% [13.2] | 18% [9.3] | 42% [17.5] |
| M2 8GB | MATH | 0% [12.7] | 3% [4.0] | 0% [4.0] | 83% [62.6] |
| M2 8GB | GPQA | 5% [7.2] | 28% [11.5] | 25% [11.2] | 92% [32.1] |
| M1 8GB | MATH | 0% [10.5] | 2% [1.3] | 0% [4.6] | 80% [59.7] |
| M1 8GB | GPQA | 5% [6.7] | 27% [10.0] | 20% [9.7] | 92% [31.9] |
(hard-100 shows the same pattern; see raw output.)

## Conclusions
- The probe is the only method that stays within budget almost everywhere (0-5% over budget on all Macs and tasks).
  Shortcuts based on one speed number exceed the budget up to 30% of the time, because relative costs (extra tries,
  long contexts) differ between chips. Using another Mac's times fails badly (80-92% over budget on 8 GB Macs).
- On Pro chips the probe also gives the lowest accuracy loss.
- On 8 GB base chips the probe is safe but too cautious: its errors there are larger (15-17% vs 6-11% on Pro chips),
  mostly over-predicting 1-try setups (+16-25% in the speed tests; M2 end-to-end decode also over-predicted), so it
  picks smaller setups and loses 7-13 points on MATH. A measured speed number does
  better on MATH there but blows GPQA budgets ~27% of the time. => Limitation + clear future work: better base-chip
  calibration. (An exploratory "probe + 1 measurement" variant did not help consistently; not pursued.)
- Unchanged from the first version: memory decides which voting setups exist on 8 GB Macs; spend time first on longer
  thinking and a bigger model, add voting only when those are maxed out or answers can be checked.

## Second recheck (sanity checks, recheck2.py)
- Ground-truth fits reproduce each Mac's own measurements within 1.8-7.4%.
- Probe vs ground truth on the MATH setups: 6.2% (M5 16c), 10.7% (M4 Pro), 16.6% (M2), 14.6% (M1) mean error,
  consistent with the earlier device-prediction results.
- Mechanism confirmed: relative to the reference Mac, 1-try setups slow down x3.0 on the M2 but 4-try setups x5.1
  (M1: x4.8 vs x7.8; M4 Pro: x1.09 vs x1.25). A single speed number cannot capture both, which is why it blows budgets.
- On the 8 GB Macs the 4B ground truth is fitted on contexts up to 4K only (8K points were the synthetic cliff), so
  8K-context times there are extrapolated.

## Caveat
Ground truth here is each Mac's speed-test-fitted cost model (synthetic runs, ~2-5% fit error, larger on 8 GB Macs),
not full problem runs; the end-to-end test (M2, M4 Pro) is the stronger real-world check, for 4 setups.
