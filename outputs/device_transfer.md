# Cross-device speed prediction (mean absolute error per measured setting)

| Mac | status | points | v1 | v2 (primary) | v2b | same-speed baseline | bandwidth roofline |
|---|---|---|---|---|---|---|---|
| M1 8GB (first run, prereg v1) | v1 prereg; v2/v2b in-sample | 16 | 24.8% | 17.6% | 15.4% | 84.3% | 35.0% |
| M1 8GB (avg of 2 runs) | v2/v2b in-sample | 16 | 22.7% | 15.7% | 14.0% | 84.5% | 36.0% |
| M5 Pro 16-core | v2 prereg | 34 | 6.6% | 7.5% | 6.3% | 6.2% | 25.7% |
| M4 Pro 20-core | rules locked before data | 34 | 50.7% | 7.7% | 7.9% | 18.3% | 30.6% |
| M2 8GB | rules locked before data | 16 | 24.5% | 18.8% | 15.6% | 76.0% | 40.5% |

Cost of 8 tries vs 1 (measured): M1 8GB: 1.7B@1K 5.94x, 4B@1K 5.87x; M5 Pro 16-core: 1.7B@1K 2.97x, 1.7B@4K 4.26x, 1.7B@8K 4.98x, 4B@1K 2.90x, 4B@4K 3.58x, 8B@1K 2.80x, 8B@4K 3.39x; M4 Pro 20-core: 1.7B@1K 3.13x, 1.7B@4K 4.72x, 1.7B@8K 6.60x, 4B@1K 2.95x, 4B@4K 3.58x, 8B@1K 3.04x, 8B@4K 3.50x; M2 8GB: 1.7B@1K 5.54x, 4B@1K 5.69x
