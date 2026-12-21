# All results, regenerated
_Generated 2026-12-21 16:49_


## Main study: cost model, MATH accuracy, k-try costs (figs 1-3)
`python analyze.py` - ok

```
Done. See outputs/summary.md and the PNG figures.
```

## AIME + energy + planner evaluation (figs 4-6)
`python analyze_v3.py` - ok

```
Done. See outputs/summary_v3.md and fig4-fig6.
```

## Agree-and-stop early stopping (fig 7)
`python early_stop.py` - ok

```
Done. See outputs/early_stop.md and fig7_early_stop.png
```

## MATH-500 (all 500) + GPQA-Diamond
`python analyze_v4.py` - ok

```
######## MATH ########
1.7B 2K | n=500 1try 0.650 [0.613-0.686] | maj@4 0.671 | cov@4 0.736 | laptop s x1    10 x4    19 (x1.96; Kinetics x4.00)
1.7B 4K | n=500 1try 0.745 [0.711-0.778] | maj@4 0.772 | cov@4 0.826 | laptop s x1    18 x4    38 (x2.15; Kinetics x4.00)
1.7B 8K | n=500 1try 0.801 [0.769-0.833] | maj@4 0.827 | cov@4 0.878 | laptop s x1    29 x4    70 (x2.39; Kinetics x4.00)
      level 1: n=43 1try@8K 0.930
      level 2: n=90 1try@8K 0.908
      level 3: n=105 1try@8K 0.907
      level 4: n=128 1try@8K 0.803
      level 5: n=134 1try@8K 0.603
  4B 2K | n=500 1try 0.765 [0.731-0.796] | maj@4 0.796 | cov@4 0.846 | laptop s x1    22 x4    37 (x1.68; Kinetics x4.00)
  4B 4K | n=500 1try 0.859 [0.831-0.884] | maj@4 0.877 | cov@4 0.926 | laptop s x1    38 x4    70 (x1.84; Kinetics x4.00)
  4B 8K | n=500 1try 0.927 [0.908-0.947] | maj@4 0.941 | cov@4 0.954 | laptop s x1    56 x4   112 (x2.02; Kinetics x4.00)
      level 1: n=43 1try@8K 0.965
      level 2: n=90 1try@8K 0.989
      level 3: n=105 1try@8K 0.981
      level 4: n=128 1try@8K 0.932
      level 5: n=134 1try@8K 0.826
   cost model check math 1.7B: measured/predicted 1.13 (old calib 1.09); per-problem error with old calib 4.9%
   cost model check math 4B: measured/predicted 1.19 (old calib 1.19); per-problem error with old calib 3.9%

######## GPQA ########
1.7B 2K | n=198 1try 0.288 [0.232-0.347] | maj@4 0.289 | cov@4 0.384 | laptop s x1    10 x4    20 (x1.98; Kinetics x4.00)
1.7B 4K | n=198 1try 0.290 [0.236-0.350] | maj@4 0.295 | cov@4 0.399 | laptop s x1    22 x4    48 (x2.17; Kinetics x4.00)
1.7B 8K | n=198 1try 0.327 [0.276-0.383] | maj@4 0.348 | cov@4 0.490 | laptop s x1    49 x4   120 (x2.45; Kinetics x4.00)
  4B 2K | n=198 1try 0.359 [0.295-0.422] | maj@4 0.371 | cov@4 0.409 | laptop s x1    23 x4    39 (x1.69; Kinetics x4.00)
  4B 4K | n=198 1try 0.414 [0.351-0.475] | maj@4 0.432 | cov@4 0.490 | laptop s x1    48 x4    89 (x1.85; Kinetics x4.00)
  4B 8K | n=198 1try 0.458 [0.399-0.520] | maj@4 0.465 | cov@4 0.596 | laptop s x1    91 x4   192 (x2.10; Kinetics x4.00)
   cost model check gpqa 1.7B: measured/predicted 1.12 (old calib 1.09); per-problem error with old calib 3.3%
   cost model check gpqa 4B: measured/predicted 1.19 (old calib 1.19); per-problem error with old calib 3.6%
```

## Run-to-run noise on the reference Mac
`python noise_check.py` - ok

```
Repeat vs original timing on the M5 Pro: n=27, mean |diff| 3.8%, median 2.9%, max 11.2%, mean signed +0.6%
```

## Cross-device speed prediction (v1/v2/v2b vs baselines)
`python device_transfer.py` - ok

```
| Mac | status | points | v1 | v2 (primary) | v2b | same-speed baseline | bandwidth roofline |
|---|---|---|---|---|---|---|---|
| M1 8GB (first run, prereg v1) | v1 prereg; v2/v2b in-sample | 16 | 24.8% | 17.6% | 15.4% | 84.3% | 35.0% |
| M1 8GB (avg of 2 runs) | v2/v2b in-sample | 16 | 22.7% | 15.7% | 14.0% | 84.5% | 36.0% |
| M5 Pro 16-core | v2 prereg | 34 | 6.6% | 7.5% | 6.3% | 6.2% | 25.7% |
| M4 Pro 20-core | rules locked before data | 34 | 50.7% | 7.7% | 7.9% | 18.3% | 30.6% |
| M2 8GB | rules locked before data | 16 | 24.5% | 18.8% | 15.6% | 76.0% | 40.5% |

Cost of 8 tries vs 1 (measured): M1 8GB: 1.7B@1K 5.94x, 4B@1K 5.87x; M5 Pro 16-core: 1.7B@1K 2.97x, 1.7B@4K 4.26x, 1.7B@8K 4.98x, 4B@1K 2.90x, 4B@4K 3.58x, 8B@1K 2.80x, 8B@4K 3.39x; M4 Pro 20-core: 1.7B@1K 3.13x, 1.7B@4K 4.72x, 1.7B@8K 6.60x, 4B@1K 2.95x, 4B@4K 3.58x, 8B@1K 3.04x, 8B@4K 3.50x; M2 8GB: 1.7B@1K 5.54x, 4B@1K 5.69x
```

## Planner picks derived from probes (M2 locked, M4 Pro derived)
`python plan_m2.py devices/m2_8gb.json` - ok

```
scales a x3.24 c x7.10 k x3.24; Kinetics wall-clock scale 1.82
config            maj   pred_s(laptop)  kinetics_s*scale  feasible
1.7B 2K x1   0.376      40.9      33.9   True
1.7B 2K x2   0.376      59.5      67.7   True
1.7B 4K x1   0.537      84.7      76.2   True
  4B 2K x1   0.571      87.8      53.9   True
1.7B 2K x4   0.403      96.6     135.5   True
  4B 2K x2   0.571     117.5     107.8   True
1.7B 4K x2   0.537     127.1     152.3   True
1.7B 8K x1   0.610     163.8     163.8   True
1.7B 2K x8   0.403     170.9     271.0   True
  4B 4K x1   0.709     174.4     118.2   True
  4B 2K x4   0.607     176.6     215.7   True
1.7B 4K x4   0.573     211.0     304.6   True
  4B 4K x2   0.709     241.4     236.5   True
1.7B 8K x2   0.610     257.1     327.6   True
  4B 2K x8   0.613     294.9     431.4   False
  4B 8K x1   0.826     296.8     226.8   True
  4B 4K x4   0.723     372.7     472.9   False
1.7B 4K x8   0.591     378.4     609.3   False
  4B 8K x2   0.826     429.9     453.7   False
1.7B 8K x4   0.654     439.7     655.1   False
  4B 4K x8   0.720     633.3     945.9   False
  4B 8K x4   0.846     685.2     907.3   False
1.7B 8K x8   0.670     801.6    1310.2   False
  4B 8K x8   0.853    1188.3    1814.6   False
T= 20s  laptop: none                               kinetics: none
T= 30s  laptop: none                               kinetics: none
T= 45s  laptop: 1.7B 2K x1 (est 0.38, 41s)         kinetics: 1.7B 2K x1 (est 0.38, 41s)
T= 60s  laptop: 1.7B 2K x1 (est 0.38, 41s)         kinetics: 4B 2K x1 (est 0.57, 88s)
T= 90s  laptop: 4B 2K x1 (est 0.57, 88s)           kinetics: 4B 2K x1 (est 0.57, 88s)
T=120s  laptop: 4B 2K x1 (est 0.57, 88s)           kinetics: 4B 4K x1 (est 0.71, 174s)
T=180s  laptop: 4B 4K x1 (est 0.71, 174s)          kinetics: 4B 4K x1 (est 0.71, 174s)
T=240s  laptop: 4B 4K x1 (est 0.71, 174s)          kinetics: 4B 8K x1 (est 0.83, 297s)
```

## End-to-end planner test (M2 pre-registered, M4 Pro)
`python analyze_e2e.py` - ok

```
===== M2 =====
config        n  real_total_s [95%CI]   real_decode_s  pred_s(locked)  err   per-problem pred err | acc [95%CI]  est_acc(M5)
1.7B 2K x1  20    40.7 [ 38.2- 43.7]     35.1       40.9    +0.4%    22.8%   | 0.40 [0.20-0.60]  0.376
      forced: 20  peak GB max: 1.4  max total s: 58.738
  4B 2K x1  20    89.1 [ 83.0- 96.3]     75.3       87.8    -1.5%    24.0%   | 0.60 [0.40-0.80]  0.571
      forced: 20  peak GB max: 2.77  max total s: 138.454
  4B 4K x1  20   172.7 [148.7-197.9]    153.9      174.4    +1.0%    21.4%   | 0.70 [0.50-0.90]  0.709
      forced: 14  peak GB max: 3.16  max total s: 295.848
  4B 8K x1   5   252.0 [162.8-341.2]    232.1      296.8   +17.8%    28.8%   | 0.80 [0.40-1.00]  0.826
      forced: 2  peak GB max: 3.88  max total s: 374.064

===== M4Pro =====
config        n  real_total_s [95%CI]   real_decode_s  pred_s(locked)  err   per-problem pred err | acc [95%CI]  est_acc(M5)
1.7B 2K x1  20    13.8 [ 13.6- 14.0]     12.4        nan     n/a     1.1%   | 0.35 [0.15-0.55]  0.376
      forced: 19  peak GB max: 1.44  max total s: 15.228
  4B 2K x1  20    29.2 [ 29.0- 29.4]     25.7        nan     n/a     8.7%   | 0.70 [0.50-0.90]  0.571
      forced: 20  peak GB max: 2.82  max total s: 29.932
  4B 4K x1  20    55.3 [ 50.2- 60.1]     50.7        nan     n/a     7.3%   | 0.70 [0.50-0.90]  0.709
      forced: 14  peak GB max: 3.24  max total s: 63.477
  4B 8K x1   5    97.6 [ 64.1-130.9]     91.9        nan     n/a     5.8%   | 0.80 [0.40-1.00]  0.826
      forced: 2  peak GB max: 3.9  max total s: 141.997
```

## Device tables for Task 1
`python analyze_devices.py` - ok

```
saved
```

## Task 1 recheck: device-aware vs shortcuts (synthetic cliff points excluded)
`python recheck_task1_nocliff.py` - ok

```
########## math ##########
 M5 Pro 16c: true-time order flips vs ref  2.6% of pairs | factor(1 measurement) 1.02, bandwidth 1.05
      probe(v2)                  picks differ from truth  11.7% | over budget   0.0% | mean loss  2.63 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth   5.0% | over budget   3.3% | mean loss  4.17 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth   3.3% | over budget   1.7% | mean loss  2.63 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  11.7% | over budget  11.7% | mean loss  9.46 pts (over-budget counted as total loss)
     M4 Pro: true-time order flips vs ref  3.9% of pairs | factor(1 measurement) 1.08, bandwidth 1.14
      probe(v2)                  picks differ from truth  26.7% | over budget   1.7% | mean loss 10.10 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth  31.7% | over budget  18.3% | mean loss 20.30 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth  30.0% | over budget  11.7% | mean loss 16.05 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  33.3% | over budget  28.3% | mean loss 25.92 pts (over-budget counted as total loss)
     M2 8GB: true-time order flips vs ref 13.2% of pairs | factor(1 measurement) 3.01, bandwidth 3.24
      probe(v2)                  picks differ from truth  65.0% | over budget   0.0% | mean loss 12.74 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth   6.7% | over budget   3.3% | mean loss  3.98 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth  20.0% | over budget   0.0% | mean loss  3.98 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  83.3% | over budget  83.3% | mean loss 62.63 pts (over-budget counted as total loss)
     M1 8GB: true-time order flips vs ref 14.3% of pairs | factor(1 measurement) 4.82, bandwidth 5.37
      probe(v2)                  picks differ from truth  60.0% | over budget   0.0% | mean loss 10.45 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth   1.7% | over budget   1.7% | mean loss  1.28 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth  28.3% | over budget   0.0% | mean loss  4.58 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  80.0% | over budget  80.0% | mean loss 59.67 pts (over-budget counted as total loss)

########## gpqa ##########
 M5 Pro 16c: true-time order flips vs ref  2.0% of pairs | factor(1 measurement) 1.02, bandwidth 1.05
      probe(v2)                  picks differ from truth  18.3% | over budget   0.0% | mean loss  1.31 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth  11.7% | over budget  10.0% | mean loss  4.38 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth   8.3% | over budget   5.0% | mean loss  2.51 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  11.7% | over budget  11.7% | mean loss  4.49 pts (over-budget counted as total loss)
     M4 Pro: true-time order flips vs ref  5.2% of pairs | factor(1 measurement) 1.09, bandwidth 1.14
      probe(v2)                  picks differ from truth  20.0% | over budget   3.3% | mean loss  3.94 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth  36.7% | over budget  30.0% | mean loss 13.19 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth  28.3% | over budget  18.3% | mean loss  9.34 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  45.0% | over budget  41.7% | mean loss 17.47 pts (over-budget counted as total loss)
     M2 8GB: true-time order flips vs ref 11.0% of pairs | factor(1 measurement) 3.05, bandwidth 3.24
      probe(v2)                  picks differ from truth  41.7% | over budget   5.0% | mean loss  7.20 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth  31.7% | over budget  28.3% | mean loss 11.45 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth  31.7% | over budget  25.0% | mean loss 11.24 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  91.7% | over budget  91.7% | mean loss 32.10 pts (over-budget counted as total loss)
     M1 8GB: true-time order flips vs ref  8.8% of pairs | factor(1 measurement) 4.84, bandwidth 5.37
      probe(v2)                  picks differ from truth  40.0% | over budget   5.0% | mean loss  6.65 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth  26.7% | over budget  26.7% | mean loss  9.95 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth  33.3% | over budget  20.0% | mean loss  9.68 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  91.7% | over budget  91.7% | mean loss 31.89 pts (over-budget counted as total loss)

########## hard100 ##########
 M5 Pro 16c: true-time order flips vs ref  2.3% of pairs | factor(1 measurement) 0.99, bandwidth 1.05
      probe(v2)                  picks differ from truth  28.3% | over budget   0.0% | mean loss  2.41 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth  16.7% | over budget  13.3% | mean loss  8.71 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth  16.7% | over budget   5.0% | mean loss  4.49 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  13.3% | over budget  10.0% | mean loss  6.80 pts (over-budget counted as total loss)
     M4 Pro: true-time order flips vs ref  3.4% of pairs | factor(1 measurement) 1.07, bandwidth 1.14
      probe(v2)                  picks differ from truth  28.3% | over budget   1.7% | mean loss  5.86 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth  30.0% | over budget  21.7% | mean loss 18.02 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth  30.0% | over budget  13.3% | mean loss 13.10 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  40.0% | over budget  36.7% | mean loss 26.97 pts (over-budget counted as total loss)
     M2 8GB: true-time order flips vs ref  9.5% of pairs | factor(1 measurement) 3.03, bandwidth 3.24
      probe(v2)                  picks differ from truth  45.0% | over budget   0.0% | mean loss  9.03 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth  15.0% | over budget  11.7% | mean loss  7.49 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth  18.3% | over budget   6.7% | mean loss  6.47 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  91.7% | over budget  91.7% | mean loss 49.71 pts (over-budget counted as total loss)
     M1 8GB: true-time order flips vs ref 10.5% of pairs | factor(1 measurement) 4.83, bandwidth 5.37
      probe(v2)                  picks differ from truth  45.0% | over budget   0.0% | mean loss  8.63 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth   8.3% | over budget   8.3% | mean loss  4.11 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth  25.0% | over budget   8.3% | mean loss  7.98 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  91.7% | over budget  91.7% | mean loss 49.25 pts (over-budget counted as total loss)
```

## Task 1 recheck: same with cliff points included
`python recheck_task1.py` - ok

```
########## math ##########
 M5 Pro 16c: true-time order flips vs ref  2.6% of pairs | factor(1 measurement) 1.02, bandwidth 1.05
      probe(v2)                  picks differ from truth  11.7% | over budget   0.0% | mean loss  2.63 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth   5.0% | over budget   3.3% | mean loss  4.17 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth   3.3% | over budget   1.7% | mean loss  2.63 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  11.7% | over budget  11.7% | mean loss  9.46 pts (over-budget counted as total loss)
     M4 Pro: true-time order flips vs ref  3.9% of pairs | factor(1 measurement) 1.08, bandwidth 1.14
      probe(v2)                  picks differ from truth  26.7% | over budget   1.7% | mean loss 10.10 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth  31.7% | over budget  18.3% | mean loss 20.30 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth  30.0% | over budget  11.7% | mean loss 16.05 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  33.3% | over budget  28.3% | mean loss 25.92 pts (over-budget counted as total loss)
     M2 8GB: true-time order flips vs ref 12.1% of pairs | factor(1 measurement) 3.19, bandwidth 3.24
      probe(v2)                  picks differ from truth  63.3% | over budget  11.7% | mean loss 21.35 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth  45.0% | over budget  21.7% | mean loss 21.67 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth  43.3% | over budget  18.3% | mean loss 19.09 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  91.7% | over budget  91.7% | mean loss 71.24 pts (over-budget counted as total loss)
     M1 8GB: true-time order flips vs ref 15.4% of pairs | factor(1 measurement) 4.42, bandwidth 5.37
      probe(v2)                  picks differ from truth  76.7% | over budget   0.0% | mean loss 18.50 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth  25.0% | over budget  11.7% | mean loss 15.37 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth  48.3% | over budget   0.0% | mean loss 12.78 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  85.0% | over budget  85.0% | mean loss 63.51 pts (over-budget counted as total loss)

########## gpqa ##########
 M5 Pro 16c: true-time order flips vs ref  2.0% of pairs | factor(1 measurement) 1.02, bandwidth 1.05
      probe(v2)                  picks differ from truth  18.3% | over budget   0.0% | mean loss  1.31 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth  11.7% | over budget  10.0% | mean loss  4.38 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth   8.3% | over budget   5.0% | mean loss  2.51 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  11.7% | over budget  11.7% | mean loss  4.49 pts (over-budget counted as total loss)
     M4 Pro: true-time order flips vs ref  5.2% of pairs | factor(1 measurement) 1.09, bandwidth 1.14
      probe(v2)                  picks differ from truth  20.0% | over budget   3.3% | mean loss  3.94 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth  36.7% | over budget  30.0% | mean loss 13.19 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth  28.3% | over budget  18.3% | mean loss  9.34 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  45.0% | over budget  41.7% | mean loss 17.47 pts (over-budget counted as total loss)
     M2 8GB: true-time order flips vs ref 12.1% of pairs | factor(1 measurement) 3.49, bandwidth 3.24
      probe(v2)                  picks differ from truth  53.3% | over budget  28.3% | mean loss 15.60 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth  56.7% | over budget  43.3% | mean loss 19.25 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth  58.3% | over budget  48.3% | mean loss 20.63 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  93.3% | over budget  93.3% | mean loss 34.02 pts (over-budget counted as total loss)
     M1 8GB: true-time order flips vs ref  8.8% of pairs | factor(1 measurement) 4.56, bandwidth 5.37
      probe(v2)                  picks differ from truth  45.0% | over budget   6.7% | mean loss  8.90 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth  41.7% | over budget  31.7% | mean loss 14.77 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth  41.7% | over budget  20.0% | mean loss 11.79 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  93.3% | over budget  93.3% | mean loss 32.27 pts (over-budget counted as total loss)

########## hard100 ##########
 M5 Pro 16c: true-time order flips vs ref  2.3% of pairs | factor(1 measurement) 0.99, bandwidth 1.05
      probe(v2)                  picks differ from truth  28.3% | over budget   0.0% | mean loss  2.41 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth  16.7% | over budget  13.3% | mean loss  8.71 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth  16.7% | over budget   5.0% | mean loss  4.49 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  13.3% | over budget  10.0% | mean loss  6.80 pts (over-budget counted as total loss)
     M4 Pro: true-time order flips vs ref  3.4% of pairs | factor(1 measurement) 1.07, bandwidth 1.14
      probe(v2)                  picks differ from truth  28.3% | over budget   1.7% | mean loss  5.86 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth  30.0% | over budget  21.7% | mean loss 18.02 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth  30.0% | over budget  13.3% | mean loss 13.10 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  40.0% | over budget  36.7% | mean loss 26.97 pts (over-budget counted as total loss)
     M2 8GB: true-time order flips vs ref 10.5% of pairs | factor(1 measurement) 3.37, bandwidth 3.24
      probe(v2)                  picks differ from truth  51.7% | over budget  15.0% | mean loss 18.02 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth  45.0% | over budget  28.3% | mean loss 22.58 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth  45.0% | over budget  30.0% | mean loss 23.14 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  93.3% | over budget  93.3% | mean loss 54.71 pts (over-budget counted as total loss)
     M1 8GB: true-time order flips vs ref  8.6% of pairs | factor(1 measurement) 4.50, bandwidth 5.37
      probe(v2)                  picks differ from truth  55.0% | over budget   0.0% | mean loss 12.08 pts (over-budget counted as total loss)
      1 measured speed factor    picks differ from truth  25.0% | over budget  16.7% | mean loss 13.36 pts (over-budget counted as total loss)
      bandwidth-only factor      picks differ from truth  38.3% | over budget   6.7% | mean loss 11.36 pts (over-budget counted as total loss)
      reference Mac's times      picks differ from truth  91.7% | over budget  91.7% | mean loss 49.04 pts (over-budget counted as total loss)
```

## Task 1 sanity checks
`python recheck2.py` - ok

```
M5 Pro 16c: own-fit error 1.7B 5.2% 4B 4.6% (points 12,11, max ctx 4B 8192) | probe vs truth on MATH configs: mean |err| 6.2%, bias +6.0% | slowdown x1 1.02 vs x4 1.09
     M4 Pro: own-fit error 1.7B 7.4% 4B 5.5% (points 12,11, max ctx 4B 8192) | probe vs truth on MATH configs: mean |err| 10.7%, bias +9.2% | slowdown x1 1.09 vs x4 1.25
     M2 8GB: own-fit error 1.7B 3.1% 4B 3.6% (points 8,6, max ctx 4B 4096) | probe vs truth on MATH configs: mean |err| 16.6%, bias +7.7% | slowdown x1 3.02 vs x4 5.10
     M1 8GB: own-fit error 1.7B 5.5% 4B 1.8% (points 8,6, max ctx 4B 4096) | probe vs truth on MATH configs: mean |err| 14.6%, bias +5.0% | slowdown x1 4.83 vs x4 7.78
```

---
# outputs/summary.md

# Analysis summary

## 1. Cost model (ms per decode step = a + c*b + k*b*ctx/1000)

| model | a: shared weight read (ms) | c: per try (ms) | k: per try per 1K ctx (ms) | fit error | share of 1-try step spent on weights @4K |
|---|---|---|---|---|---|
| 0.6B | 0.93 | 0.39 | 0.503 | 9.0% | 28% |
| 1.7B | 3.09 | 0.94 | 0.443 | 6.3% | 53% |
| 4B | 7.36 | 1.36 | 0.662 | 4.3% | 64% |
| 8B | 13.48 | 2.68 | 0.667 | 4.5% | 71% |
| 14B | 23.45 | 5.45 | 0.806 | 4.6% | 73% |
| R1-1.5B | 3.62 | 0.54 | 0.145 | 4.3% | 76% |
| R1-7B | 12.58 | 2.21 | 0.382 | 5.8% | 77% |
| R1-14B | 23.00 | 6.04 | 1.037 | 4.0% | 69% |
| 4B-3bit | 4.98 | 1.60 | 0.706 | 5.2% | 53% |
| 4B-6bit | 9.88 | 1.59 | 0.734 | 5.4% | 68% |
| 4B-8bit | 13.45 | 1.70 | 0.760 | 4.8% | 74% |

## 2. Validation on real runs (8 parallel tries, 8K budget)

| model | predicted total (s) | measured total (s) | scale factor | per-problem error after scaling |
|---|---|---|---|---|
| 0.6B | 4339 | 4325 | 1.00 | 3.5% |
| 1.7B | 16622 | 18092 | 1.09 | 2.5% |
| 4B | 22863 | 27297 | 1.19 | 3.1% |
| 8B | 32904 | 38863 | 1.18 | 2.7% |
| 14B | 16113 | 18474 | 1.15 | 2.1% |
| R1-1.5B | 7782 | 10763 | 1.38 | 2.0% |
| R1-7B | 19064 | 24636 | 1.29 | 2.4% |
| R1-14B | 15069 | 18224 | 1.21 | 3.8% |
| 4B-3bit | 9816 | 12053 | 1.23 | 0.8% |
| 4B-6bit | 8066 | 9521 | 1.18 | 3.4% |
| 4B-8bit | 9071 | 9906 | 1.09 | 2.9% |

## 3. Accuracy with 95% bootstrap intervals (1 try; 8 tries with voting; 8 tries best-of)

| model | budget | 1 try | maj@8 | cov@8 | laptop s (1 try) | laptop s (8 tries) |
|---|---|---|---|---|---|---|
| 0.6B | 2048 | 0.14 [0.04-0.25] | 0.15 [0.03-0.28] | 0.23 [0.10-0.40] | 4 | 18 |
| 0.6B | 4096 | 0.18 [0.07-0.31] | 0.18 [0.07-0.32] | 0.33 [0.17-0.50] | 9 | 49 |
| 0.6B | 8192 | 0.20 [0.10-0.33] | 0.23 [0.10-0.40] | 0.37 [0.20-0.53] | 24 | 144 |
| 1.7B | 2048 | 0.38 [0.30-0.46] | 0.40 [0.31-0.49] | 0.56 [0.46-0.67] | 10 | 33 |
| 1.7B | 4096 | 0.54 [0.45-0.62] | 0.59 [0.50-0.68] | 0.70 [0.61-0.80] | 21 | 78 |
| 1.7B | 8192 | 0.61 [0.54-0.69] | 0.67 [0.58-0.76] | 0.79 [0.71-0.87] | 42 | 181 |
| 4B | 2048 | 0.57 [0.48-0.66] | 0.61 [0.52-0.71] | 0.69 [0.60-0.77] | 23 | 59 |
| 4B | 4096 | 0.71 [0.63-0.79] | 0.72 [0.64-0.81] | 0.83 [0.75-0.91] | 46 | 136 |
| 4B | 8192 | 0.83 [0.76-0.89] | 0.85 [0.78-0.92] | 0.89 [0.82-0.95] | 80 | 273 |
| 8B | 2048 | 0.58 [0.48-0.66] | 0.60 [0.51-0.69] | 0.68 [0.59-0.77] | 41 | 99 |
| 8B | 4096 | 0.74 [0.66-0.81] | 0.76 [0.68-0.83] | 0.83 [0.75-0.90] | 79 | 210 |
| 8B | 8192 | 0.83 [0.77-0.90] | 0.86 [0.79-0.93] | 0.91 [0.86-0.96] | 130 | 389 |
| 14B | 2048 | 0.60 [0.45-0.75] | 0.60 [0.43-0.75] | 0.67 [0.50-0.83] | 69 | 174 |
| 14B | 4096 | 0.69 [0.55-0.83] | 0.70 [0.53-0.83] | 0.80 [0.63-0.93] | 129 | 342 |
| 14B | 8192 | 0.82 [0.70-0.93] | 0.85 [0.72-0.97] | 0.93 [0.83-1.00] | 212 | 616 |
| R1-1.5B | 2048 | 0.50 [0.43-0.58] | 0.56 [0.47-0.65] | 0.71 [0.62-0.80] | 12 | 26 |
| R1-1.5B | 4096 | 0.57 [0.50-0.64] | 0.66 [0.56-0.74] | 0.81 [0.73-0.88] | 23 | 54 |
| R1-1.5B | 8192 | 0.61 [0.54-0.68] | 0.71 [0.63-0.80] | 0.84 [0.77-0.91] | 39 | 108 |
| R1-7B | 2048 | 0.58 [0.50-0.67] | 0.64 [0.54-0.73] | 0.75 [0.67-0.83] | 39 | 86 |
| R1-7B | 4096 | 0.69 [0.61-0.76] | 0.71 [0.63-0.80] | 0.87 [0.80-0.94] | 64 | 157 |
| R1-7B | 8192 | 0.79 [0.72-0.85] | 0.83 [0.76-0.89] | 0.93 [0.87-0.98] | 90 | 246 |
| R1-14B | 2048 | 0.58 [0.43-0.73] | 0.65 [0.48-0.80] | 0.70 [0.53-0.87] | 71 | 190 |
| R1-14B | 4096 | 0.67 [0.54-0.81] | 0.74 [0.57-0.88] | 0.83 [0.67-0.97] | 126 | 364 |
| R1-14B | 8192 | 0.77 [0.65-0.90] | 0.83 [0.70-0.97] | 0.93 [0.83-1.00] | 188 | 607 |
| 4B-3bit | 2048 | 0.20 [0.09-0.34] | 0.27 [0.13-0.43] | 0.27 [0.10-0.43] | 19 | 61 |
| 4B-3bit | 4096 | 0.25 [0.12-0.40] | 0.23 [0.10-0.40] | 0.37 [0.20-0.53] | 41 | 151 |
| 4B-3bit | 8192 | 0.42 [0.27-0.59] | 0.47 [0.31-0.64] | 0.57 [0.37-0.73] | 93 | 402 |
| 4B-6bit | 2048 | 0.60 [0.44-0.76] | 0.63 [0.43-0.80] | 0.70 [0.53-0.87] | 30 | 71 |
| 4B-6bit | 4096 | 0.70 [0.55-0.84] | 0.73 [0.57-0.87] | 0.80 [0.67-0.93] | 58 | 158 |
| 4B-6bit | 8192 | 0.79 [0.65-0.90] | 0.83 [0.70-0.97] | 0.90 [0.77-1.00] | 100 | 317 |
| 4B-8bit | 2048 | 0.59 [0.42-0.75] | 0.63 [0.47-0.80] | 0.67 [0.50-0.83] | 36 | 76 |
| 4B-8bit | 4096 | 0.68 [0.53-0.82] | 0.73 [0.57-0.88] | 0.80 [0.63-0.93] | 70 | 168 |
| 4B-8bit | 8192 | 0.81 [0.68-0.92] | 0.83 [0.70-0.97] | 0.97 [0.90-1.00] | 117 | 330 |

## 4. Cost of k tries relative to 1 try (8K budget)

| model | k=2 laptop / Kinetics | k=4 laptop / Kinetics | k=8 laptop / Kinetics |
|---|---|---|---|
| 0.6B | 1.73x / 2.00x | 3.18x / 4.00x | 6.06x / 8.00x |
| 1.7B | 1.49x / 2.00x | 2.43x / 4.00x | 4.29x / 8.00x |
| 4B | 1.37x / 2.00x | 2.06x / 4.00x | 3.42x / 8.00x |
| 8B | 1.31x / 2.00x | 1.88x / 4.00x | 2.99x / 8.00x |
| 14B | 1.29x / 2.00x | 1.84x / 4.00x | 2.91x / 8.00x |
| R1-1.5B | 1.30x / 2.00x | 1.81x / 4.00x | 2.76x / 8.00x |
| R1-7B | 1.31x / 2.00x | 1.82x / 4.00x | 2.74x / 8.00x |
| R1-14B | 1.36x / 2.00x | 2.01x / 4.00x | 3.23x / 8.00x |
| 4B-3bit | 1.48x / 2.00x | 2.44x / 4.00x | 4.34x / 8.00x |
| 4B-6bit | 1.34x / 2.00x | 1.97x / 4.00x | 3.18x / 8.00x |
| 4B-8bit | 1.28x / 2.00x | 1.80x / 4.00x | 2.81x / 8.00x |

## 5. Pareto frontiers (best accuracy for the cost)

- **maj, real laptop cost:** 0.6B 2K x1 (0.14) -> 0.6B 4K x1 (0.18) -> 1.7B 2K x1 (0.38) -> R1-1.5B 2K x1 (0.50) -> R1-1.5B 2K x4 (0.54) -> R1-1.5B 4K x1 (0.57) -> 4B-6bit 2K x1 (0.60) -> R1-1.5B 4K x4 (0.63) -> 4B 4K x1 (0.71) -> 8B 4K x1 (0.74) -> 4B 8K x1 (0.83) -> 8B 8K x1 (0.83) -> 4B 8K x4 (0.85) -> 8B 8K x4 (0.86) -> 8B 8K x8 (0.86)
- **maj, Kinetics-style cost (weights free):** 0.6B 2K x1 (0.14) -> R1-1.5B 2K x1 (0.50) -> R1-1.5B 4K x1 (0.57) -> 4B-8bit 2K x1 (0.59) -> 4B-6bit 2K x1 (0.60) -> R1-1.5B 8K x1 (0.61) -> R1-7B 4K x1 (0.69) -> 4B 4K x1 (0.71) -> 8B 4K x1 (0.74) -> R1-7B 8K x1 (0.79) -> 4B 8K x1 (0.83) -> 8B 8K x1 (0.83) -> 4B 8K x4 (0.85) -> 8B 8K x4 (0.86) -> 8B 8K x8 (0.86)
- **cov, real laptop cost:** 0.6B 2K x1 (0.14) -> 0.6B 2K x2 (0.17) -> 0.6B 4K x1 (0.18) -> 0.6B 2K x4 (0.19) -> 1.7B 2K x1 (0.38) -> R1-1.5B 2K x1 (0.50) -> R1-1.5B 2K x2 (0.60) -> R1-1.5B 2K x4 (0.68) -> R1-1.5B 2K x8 (0.71) -> R1-1.5B 4K x4 (0.76) -> R1-1.5B 4K x8 (0.81) -> 4B 8K x1 (0.83) -> R1-1.5B 8K x8 (0.84) -> 4B 8K x2 (0.86) -> R1-7B 4K x8 (0.87) -> R1-7B 8K x4 (0.90) -> R1-7B 8K x8 (0.93) -> 4B-8bit 8K x8 (0.97)
- **cov, Kinetics-style cost (weights free):** 0.6B 2K x1 (0.14) -> R1-1.5B 2K x1 (0.50) -> R1-1.5B 2K x2 (0.60) -> R1-1.5B 2K x4 (0.68) -> R1-7B 4K x1 (0.69) -> 4B 4K x1 (0.71) -> R1-1.5B 4K x4 (0.76) -> R1-7B 8K x1 (0.79) -> 4B 8K x1 (0.83) -> 8B 8K x1 (0.83) -> R1-7B 8K x2 (0.85) -> 4B 8K x2 (0.86) -> 8B 8K x2 (0.88) -> R1-7B 8K x4 (0.90) -> R1-7B 8K x8 (0.93) -> 4B-8bit 8K x8 (0.97)

## 6. Best choice for a given laptop time per question

(Kinetics-style planner uses its own cost x 1.97, the median laptop/Kinetics ratio.)


**metric: maj**

| time budget | laptop-aware choice | acc | Kinetics-style choice | acc | its real time |
|---|---|---|---|---|---|
| 10s | 0.6B 4K x1 | 0.179 | R1-1.5B 4K x1 | 0.566 | 23s (OVER) |
| 20s | R1-1.5B 2K x4 | 0.543 | R1-1.5B 8K x1 | 0.610 | 39s (OVER) |
| 30s | 4B-6bit 2K x1 | 0.600 | 4B 4K x1 | 0.709 | 46s (OVER) |
| 45s | R1-1.5B 4K x4 | 0.626 | R1-7B 8K x1 | 0.789 | 90s (OVER) |
| 60s | 4B 4K x1 | 0.709 | 4B 8K x1 | 0.826 | 80s (OVER) |
| 90s | 4B 8K x1 | 0.826 | 8B 8K x1 | 0.834 | 130s (OVER) |
| 120s | 4B 8K x1 | 0.826 | 8B 8K x1 | 0.834 | 130s (OVER) |
| 180s | 4B 8K x4 | 0.846 | 8B 8K x1 | 0.834 | 130s |
| 300s | 8B 8K x4 | 0.856 | 8B 8K x4 | 0.856 | 245s |
| 600s | 8B 8K x8 | 0.863 | 8B 8K x8 | 0.863 | 389s |

**metric: cov**

| time budget | laptop-aware choice | acc | Kinetics-style choice | acc | its real time |
|---|---|---|---|---|---|
| 10s | 0.6B 2K x4 | 0.193 | R1-1.5B 2K x2 | 0.599 | 14s (OVER) |
| 20s | R1-1.5B 2K x4 | 0.676 | R1-1.5B 4K x2 | 0.676 | 28s (OVER) |
| 30s | R1-1.5B 2K x8 | 0.710 | 4B 4K x1 | 0.709 | 46s (OVER) |
| 45s | R1-1.5B 4K x4 | 0.756 | R1-7B 8K x1 | 0.789 | 90s (OVER) |
| 60s | R1-1.5B 4K x8 | 0.810 | 4B 8K x1 | 0.826 | 80s (OVER) |
| 90s | 4B 8K x1 | 0.826 | R1-7B 8K x2 | 0.852 | 118s (OVER) |
| 120s | 4B 8K x2 | 0.864 | 4B 8K x2 | 0.864 | 109s |
| 180s | R1-7B 8K x4 | 0.898 | R1-7B 8K x4 | 0.898 | 163s |
| 300s | R1-7B 8K x8 | 0.930 | R1-7B 8K x8 | 0.930 | 246s |
| 600s | 4B-8bit 8K x8 | 0.967 | 4B-8bit 8K x8 | 0.967 | 330s |


---
# outputs/summary_v3.md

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


---
# outputs/early_stop.md

# Agree-and-stop parallel sampling (offline evaluation)


## MATH (100 problems)

| method | accuracy | laptop s | stopped early |
|---|---|---|---|
| 1.7B 2K stop@2-of-3 | 0.395 | 17 | 0% |
| 1.7B 2K stop@2-of-4 | 0.404 | 20 | 0% |
| 1.7B 2K stop@2-of-8 | 0.403 | 33 | 1% |
| 1.7B 4K stop@2-of-3 | 0.561 | 37 | 15% |
| 1.7B 4K stop@2-of-4 | 0.573 | 45 | 18% |
| 1.7B 4K stop@2-of-8 | 0.591 | 75 | 24% |
| 1.7B 8K stop@2-of-3 | 0.645 | 79 | 43% |
| 1.7B 8K stop@2-of-4 | 0.652 | 96 | 49% |
| 1.7B 8K stop@2-of-8 | 0.665 | 161 | 58% |
| 4B 2K stop@2-of-3 | 0.598 | 33 | 1% |
| 4B 2K stop@2-of-4 | 0.607 | 39 | 1% |
| 4B 2K stop@2-of-8 | 0.613 | 59 | 2% |
| 4B 4K stop@2-of-3 | 0.720 | 71 | 24% |
| 4B 4K stop@2-of-4 | 0.723 | 83 | 26% |
| 4B 4K stop@2-of-8 | 0.720 | 129 | 30% |
| 4B 8K stop@2-of-3 | 0.844 | 131 | 62% |
| 4B 8K stop@2-of-4 | 0.846 | 153 | 66% |
| 4B 8K stop@2-of-8 | 0.843 | 238 | 72% |
| 8B 2K stop@2-of-3 | 0.596 | 58 | 1% |
| 8B 2K stop@2-of-4 | 0.598 | 66 | 1% |
| 8B 2K stop@2-of-8 | 0.605 | 99 | 2% |
| 8B 4K stop@2-of-3 | 0.748 | 115 | 26% |
| 8B 4K stop@2-of-4 | 0.753 | 132 | 28% |
| 8B 4K stop@2-of-8 | 0.755 | 201 | 33% |
| 8B 8K stop@2-of-3 | 0.850 | 197 | 67% |
| 8B 8K stop@2-of-4 | 0.856 | 225 | 71% |
| 8B 8K stop@2-of-8 | 0.863 | 338 | 75% |

**Best-accuracy-per-time frontier without agree-and-stop:** 1.7B 2K x1 (0.38, 10s) -> 1.7B 2K x4 (0.40, 20s) -> 1.7B 4K x1 (0.54, 21s) -> 4B 2K x1 (0.57, 23s) -> 4B 2K x4 (0.61, 39s) -> 1.7B 8K x1 (0.61, 42s) -> 4B 4K x1 (0.71, 46s) -> 8B 4K x1 (0.74, 79s) -> 4B 8K x1 (0.83, 80s) -> 8B 8K x1 (0.83, 130s) -> 4B 8K x4 (0.85, 165s) -> 8B 8K x4 (0.86, 245s) -> 8B 8K x8 (0.86, 389s)

**Frontier with agree-and-stop allowed:** 1.7B 2K x1 (0.38, 10s) -> 1.7B 2K stop@2-of-3 (0.40, 17s) -> 1.7B 2K stop@2-of-4 (0.40, 20s) -> 1.7B 4K x1 (0.54, 21s) -> 4B 2K x1 (0.57, 23s) -> 4B 2K stop@2-of-3 (0.60, 33s) -> 4B 2K stop@2-of-4 (0.61, 39s) -> 1.7B 8K x1 (0.61, 42s) -> 4B 4K x1 (0.71, 46s) -> 4B 4K stop@2-of-3 (0.72, 71s) -> 8B 4K x1 (0.74, 79s) -> 4B 8K x1 (0.83, 80s) -> 8B 8K x1 (0.83, 130s) -> 4B 8K stop@2-of-3 (0.84, 131s) -> 8B 8K stop@2-of-3 (0.85, 197s) -> 8B 8K stop@2-of-4 (0.86, 225s) -> 8B 8K stop@2-of-8 (0.86, 338s)

| time budget | best without | best with agree-and-stop | gain |
|---|---|---|---|
| 10s | nan | nan | +nan pts |
| 17s | 0.376 | 0.395 | +1.9 pts |
| 20s | 0.403 | 0.404 | +0.0 pts |
| 21s | 0.403 | 0.404 | +0.0 pts |
| 23s | 0.537 | 0.537 | +0.0 pts |
| 33s | 0.571 | 0.571 | +0.0 pts |
| 39s | 0.607 | 0.607 | +0.0 pts |
| 42s | 0.607 | 0.607 | +0.0 pts |
| 46s | 0.610 | 0.610 | +0.0 pts |
| 71s | 0.709 | 0.709 | +0.0 pts |
| 79s | 0.709 | 0.720 | +1.1 pts |
| 80s | 0.826 | 0.826 | +0.0 pts |
| 130s | 0.834 | 0.834 | +0.0 pts |
| 131s | 0.834 | 0.844 | +1.1 pts |
| 197s | 0.846 | 0.846 | +0.0 pts |
| 225s | 0.846 | 0.856 | +1.0 pts |
| 338s | 0.856 | 0.863 | +0.7 pts |

## AIME (60 problems)

| method | accuracy | laptop s | stopped early |
|---|---|---|---|
| 1.7B 4K stop@2-of-3 | 0.107 | 38 | 0% |
| 1.7B 4K stop@2-of-4 | 0.121 | 46 | 0% |
| 1.7B 8K stop@2-of-3 | 0.185 | 96 | 7% |
| 1.7B 8K stop@2-of-4 | 0.188 | 119 | 10% |
| 1.7B 16K stop@2-of-3 | 0.274 | 248 | 22% |
| 1.7B 16K stop@2-of-4 | 0.287 | 309 | 25% |
| 4B 4K stop@2-of-3 | 0.276 | 70 | 1% |
| 4B 4K stop@2-of-4 | 0.271 | 82 | 2% |
| 4B 8K stop@2-of-3 | 0.453 | 162 | 19% |
| 4B 8K stop@2-of-4 | 0.467 | 194 | 20% |
| 4B 16K stop@2-of-3 | 0.653 | 337 | 55% |
| 4B 16K stop@2-of-4 | 0.658 | 405 | 58% |
| 8B 4K stop@2-of-3 | 0.287 | 114 | 2% |
| 8B 4K stop@2-of-4 | 0.304 | 132 | 2% |
| 8B 8K stop@2-of-3 | 0.454 | 246 | 21% |
| 8B 8K stop@2-of-4 | 0.471 | 288 | 23% |
| 8B 16K stop@2-of-3 | 0.665 | 469 | 57% |
| 8B 16K stop@2-of-4 | 0.679 | 544 | 60% |

**Best-accuracy-per-time frontier without agree-and-stop:** 1.7B 4K x1 (0.10, 21s) -> 4B 4K x1 (0.28, 45s) -> 4B 8K x1 (0.42, 95s) -> 8B 8K x1 (0.43, 157s) -> 4B 16K x1 (0.60, 181s) -> 8B 16K x1 (0.63, 282s) -> 4B 16K x4 (0.66, 437s) -> 8B 16K x4 (0.68, 605s)

**Frontier with agree-and-stop allowed:** 1.7B 4K x1 (0.10, 21s) -> 1.7B 4K stop@2-of-3 (0.11, 38s) -> 4B 4K x1 (0.28, 45s) -> 4B 8K x1 (0.42, 95s) -> 8B 8K x1 (0.43, 157s) -> 4B 8K stop@2-of-3 (0.45, 162s) -> 4B 16K x1 (0.60, 181s) -> 8B 16K x1 (0.63, 282s) -> 4B 16K stop@2-of-3 (0.65, 337s) -> 4B 16K stop@2-of-4 (0.66, 405s) -> 8B 16K stop@2-of-3 (0.67, 469s) -> 8B 16K stop@2-of-4 (0.68, 544s)

| time budget | best without | best with agree-and-stop | gain |
|---|---|---|---|
| 21s | nan | nan | +nan pts |
| 38s | 0.096 | 0.107 | +1.1 pts |
| 45s | 0.275 | 0.275 | +0.0 pts |
| 95s | 0.275 | 0.276 | +0.1 pts |
| 157s | 0.433 | 0.433 | +0.0 pts |
| 162s | 0.433 | 0.433 | +0.0 pts |
| 181s | 0.433 | 0.453 | +1.9 pts |
| 282s | 0.604 | 0.604 | +0.0 pts |
| 337s | 0.629 | 0.653 | +2.4 pts |
| 405s | 0.629 | 0.653 | +2.4 pts |
| 469s | 0.658 | 0.665 | +0.7 pts |
| 544s | 0.658 | 0.665 | +0.7 pts |


---
# outputs/device_transfer.md

# Cross-device speed prediction (mean absolute error per measured setting)

| Mac | status | points | v1 | v2 (primary) | v2b | same-speed baseline | bandwidth roofline |
|---|---|---|---|---|---|---|---|
| M1 8GB (first run, prereg v1) | v1 prereg; v2/v2b in-sample | 16 | 24.8% | 17.6% | 15.4% | 84.3% | 35.0% |
| M1 8GB (avg of 2 runs) | v2/v2b in-sample | 16 | 22.7% | 15.7% | 14.0% | 84.5% | 36.0% |
| M5 Pro 16-core | v2 prereg | 34 | 6.6% | 7.5% | 6.3% | 6.2% | 25.7% |
| M4 Pro 20-core | rules locked before data | 34 | 50.7% | 7.7% | 7.9% | 18.3% | 30.6% |
| M2 8GB | rules locked before data | 16 | 24.5% | 18.8% | 15.6% | 76.0% | 40.5% |

Cost of 8 tries vs 1 (measured): M1 8GB: 1.7B@1K 5.94x, 4B@1K 5.87x; M5 Pro 16-core: 1.7B@1K 2.97x, 1.7B@4K 4.26x, 1.7B@8K 4.98x, 4B@1K 2.90x, 4B@4K 3.58x, 8B@1K 2.80x, 8B@4K 3.39x; M4 Pro 20-core: 1.7B@1K 3.13x, 1.7B@4K 4.72x, 1.7B@8K 6.60x, 4B@1K 2.95x, 4B@4K 3.58x, 8B@1K 3.04x, 8B@4K 3.50x; M2 8GB: 1.7B@1K 5.54x, 4B@1K 5.69x

