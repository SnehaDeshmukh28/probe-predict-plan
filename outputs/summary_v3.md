# Analysis v3: MATH + AIME + energy + planner

## 1. Chip power during generation (AIME runs, 4 parallel tries)

| model | mean chip W | median per-problem W | energy/problem (kJ) | problems with power data |
|---|---|---|---|---|
| 1.7B | 18.7 | 18.6 | 6.0 | 60/60 |
| 4B | 21.7 | 22.3 | 9.5 | 60/60 |
| 8B | 18.5 | 19.2 | 11.2 | 60/60 |

_Chip power = CPU+GPU(+ANE) from powermetrics; excludes display/DRAM/other components._

## 2. AIME 2024+2025 (60 problems): accuracy, laptop time, energy per correct answer

Cost-model scale factors on AIME runs: 1.7B 1.03, 4B 1.07, 8B 1.08

| config | maj@k | cov@k | laptop s | Kinetics-style s | k-try cost vs 1 (laptop) | kJ/question | kJ per correct (maj) |
|---|---|---|---|---|---|---|---|
| 1.7B 4K x1 | 0.096 | 0.096 | 21 | 8 | 1.00x | 0.4 | 4.1 |
| 1.7B 4K x2 | 0.096 | 0.133 | 29 | 16 | 1.38x | 0.5 | 5.7 |
| 1.7B 4K x4 | 0.121 | 0.167 | 46 | 33 | 2.15x | 0.9 | 7.1 |
| 1.7B 8K x1 | 0.163 | 0.163 | 49 | 23 | 1.00x | 0.9 | 5.7 |
| 1.7B 8K x2 | 0.163 | 0.233 | 73 | 47 | 1.48x | 1.4 | 8.4 |
| 1.7B 8K x4 | 0.179 | 0.300 | 120 | 94 | 2.43x | 2.2 | 12.5 |
| 1.7B 16K x1 | 0.254 | 0.254 | 115 | 68 | 1.00x | 2.2 | 8.5 |
| 1.7B 16K x2 | 0.254 | 0.361 | 185 | 136 | 1.61x | 3.5 | 13.6 |
| 1.7B 16K x4 | 0.279 | 0.483 | 323 | 272 | 2.80x | 6.0 | 21.6 |
| 4B 4K x1 | 0.275 | 0.275 | 45 | 12 | 1.00x | 1.0 | 3.5 |
| 4B 4K x2 | 0.275 | 0.311 | 57 | 25 | 1.28x | 1.2 | 4.5 |
| 4B 4K x4 | 0.271 | 0.350 | 82 | 50 | 1.83x | 1.8 | 6.6 |
| 4B 8K x1 | 0.417 | 0.417 | 95 | 34 | 1.00x | 2.1 | 5.0 |
| 4B 8K x2 | 0.417 | 0.489 | 130 | 68 | 1.37x | 2.8 | 6.8 |
| 4B 8K x4 | 0.467 | 0.533 | 198 | 136 | 2.09x | 4.3 | 9.2 |
| 4B 16K x1 | 0.604 | 0.604 | 181 | 82 | 1.00x | 3.9 | 6.5 |
| 4B 16K x2 | 0.604 | 0.683 | 268 | 164 | 1.48x | 5.8 | 9.6 |
| 4B 16K x4 | 0.658 | 0.717 | 437 | 328 | 2.41x | 9.5 | 14.4 |
| 8B 4K x1 | 0.267 | 0.267 | 78 | 18 | 1.00x | 1.4 | 5.4 |
| 8B 4K x2 | 0.267 | 0.314 | 96 | 37 | 1.24x | 1.8 | 6.6 |
| 8B 4K x4 | 0.304 | 0.350 | 133 | 73 | 1.71x | 2.5 | 8.1 |
| 8B 8K x1 | 0.433 | 0.433 | 157 | 45 | 1.00x | 2.9 | 6.7 |
| 8B 8K x2 | 0.433 | 0.506 | 204 | 90 | 1.30x | 3.8 | 8.7 |
| 8B 8K x4 | 0.471 | 0.567 | 295 | 180 | 1.88x | 5.5 | 11.6 |
| 8B 16K x1 | 0.629 | 0.629 | 282 | 101 | 1.00x | 5.2 | 8.3 |
| 8B 16K x2 | 0.629 | 0.711 | 394 | 201 | 1.40x | 7.3 | 11.6 |
| 8B 16K x4 | 0.679 | 0.767 | 605 | 402 | 2.14x | 11.2 | 16.5 |

## 3. Planner evaluation (plan on half the problems, score on the other half; 200 random splits)

Both planners use the same accuracy estimates; they differ only in the cost model. The Kinetics-style planner ignores weight-loading and is rescaled to wall-clock with its median ratio.


**MATH (100 problems; 1.7B/4B/8B), metric maj**

| time budget (s) | laptop-aware acc | Kinetics-style acc | laptop-aware over budget | Kinetics-style over budget | Kinetics-style mean real time |
|---|---|---|---|---|---|
| 15 | 0.506 | 0.562 | 0% | 100% | 31s |
| 20 | 0.546 | 0.589 | 0% | 100% | 38s |
| 30 | 0.547 | 0.701 | 0% | 100% | 49s |
| 45 | 0.598 | 0.784 | 2% | 100% | 89s |
| 60 | 0.705 | 0.821 | 0% | 100% | 81s |
| 90 | 0.827 | 0.827 | 2% | 70% | 115s |
| 120 | 0.826 | 0.827 | 2% | 68% | 115s |
| 180 | 0.834 | 0.821 | 0% | 0% | 124s |
| 300 | 0.841 | 0.837 | 0% | 0% | 177s |

**MATH (100 problems; 1.7B/4B/8B), metric cov**

| time budget (s) | laptop-aware acc | Kinetics-style acc | laptop-aware over budget | Kinetics-style over budget | Kinetics-style mean real time |
|---|---|---|---|---|---|
| 15 | 0.595 | 0.581 | 0% | 23% | 19s |
| 20 | 0.671 | 0.664 | 0% | 41% | 22s |
| 30 | 0.700 | 0.688 | 0% | 84% | 45s |
| 45 | 0.750 | 0.774 | 0% | 86% | 82s |
| 60 | 0.802 | 0.814 | 2% | 98% | 81s |
| 90 | 0.802 | 0.831 | 0% | 82% | 110s |
| 120 | 0.847 | 0.847 | 4% | 8% | 110s |
| 180 | 0.881 | 0.886 | 2% | 2% | 163s |
| 300 | 0.923 | 0.886 | 0% | 0% | 180s |

**AIME (60 problems; 1.7B/4B/8B), metric maj**

| time budget (s) | laptop-aware acc | Kinetics-style acc | laptop-aware over budget | Kinetics-style over budget | Kinetics-style mean real time |
|---|---|---|---|---|---|
| 60 | 0.272 | 0.290 | 0% | 48% | 64s |
| 90 | 0.258 | 0.416 | 0% | 100% | 135s |
| 120 | 0.414 | 0.416 | 0% | 64% | 135s |
| 180 | 0.508 | 0.611 | 46% | 59% | 218s |
| 240 | 0.608 | 0.615 | 0% | 76% | 259s |
| 300 | 0.614 | 0.615 | 9% | 9% | 259s |
| 450 | 0.632 | 0.615 | 22% | 0% | 259s |
| 600 | 0.647 | 0.628 | 27% | 0% | 336s |

**AIME (60 problems; 1.7B/4B/8B), metric cov**

| time budget (s) | laptop-aware acc | Kinetics-style acc | laptop-aware over budget | Kinetics-style over budget | Kinetics-style mean real time |
|---|---|---|---|---|---|
| 60 | 0.308 | 0.325 | 0% | 24% | 66s |
| 90 | 0.344 | 0.412 | 0% | 100% | 138s |
| 120 | 0.399 | 0.424 | 1% | 74% | 136s |
| 180 | 0.542 | 0.602 | 48% | 59% | 222s |
| 240 | 0.585 | 0.606 | 1% | 74% | 259s |
| 300 | 0.668 | 0.642 | 4% | 4% | 264s |
| 450 | 0.692 | 0.687 | 17% | 0% | 364s |
| 600 | 0.715 | 0.691 | 36% | 0% | 394s |
