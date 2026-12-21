# Cross-device transfer results (scored 18 Oct 2026 00:35 IST)
Prereg file sha256 at scoring time: a4ecfc9533e64c32eaeb22bd1be5d10c6ef3ddcde9f2f730a2e4460d067e67a9 (unchanged)

| Target | Points | v1 | v2 (primary) | v2b | Same-speed baseline |
|---|---|---|---|---|---|
| M1 Air 8GB (7-core), 5.4x less bandwidth | 16 | 24.8% (prereg) | 17.6% (in-sample) | 15.4% (in-sample) | 84.3% |
| M5 Pro 24GB (16-core), ~1.05x bandwidth | 35 | 6.6% | 7.5% (prereg) | 6.3% | 6.2% |

Notes
- M5 Pro (16-core) test: v2 meets the pre-set "strong" bar (<=10%) but does not beat the same-speed baseline,
  because the two M5 Pros are nearly identical in memory bandwidth. It shows cross-unit reproducibility, not transfer.
- 23% less GPU compute on the 16-core M5 Pro barely changed decode speed: decode at <=8 tries is memory-bound on M5 Pro.
  Scaling per-try cost by compute (v1 x1.23, v2 x1.33) slightly over-predicts.
- M1 repeat measurements: 3 of 4 within 6%, one +41% (fanless thermal/background noise).
- 8-vs-1 try cost: M5 Pro 2.8-5.0x, M1 5.9x; Kinetics-style assumption 8x.
- Out-of-sample transfer test of v2 on a genuinely different chip still needed (e.g. M2/M3/M4 non-Pro).

## M4 Pro 24GB (20-core), scored 18 Oct 2026 12:50 IST, rules locked 17 Oct 21:05 (code sha256 79da402a..., prereg a4ecfc95... unchanged)
Probe: 254.7 GB/s, 7.53 fp16 TFLOPS (4.0x below M5 Pro), q4 increment ratio 1.64.
| v1 | v2 (primary) | v2b | same-speed baseline |
| 50.7% | 7.7% (median 5.4%, worst 23.0%) | 7.9% | 18.3% |
- First genuinely out-of-sample test of v2 on a different chip generation: strong (<=10%) and 2.4x better than baseline.
- v1 fails badly: raw fp16 TFLOPS (M5 GPU matmul accelerators) misstates per-try decode cost; the 4-bit kernel probe captures it.
- 8-vs-1 try cost: 2.95-6.6x (8x assumed).

## M2 8GB (10-core), scored 18 Oct 2026 13:30 IST, rules unchanged (code sha256 79da402a...)
Probe: 89.1 GB/s, 3.36 TFLOPS.
| v1 | v2 (primary) | v2b | same-speed baseline |
| 24.5% | 18.8% (median 15.7%) | 15.6% (median 7.9%) | 76.0% |
Without 4B@8K (8 GB memory cliff, see below): v1 21.0%, v2 14.8%, v2b 11.2% (exclusion NOT pre-registered; report both).
- 8 GB memory cliff: 4B at 8K context, 1 try, peak ~4.0 GB, is 2-6x slower than trend on BOTH 8 GB Macs
  (M1: 107/100 ms vs ~66 expected; M2: 231 ms vs ~51 predicted). Reproducible; likely memory pressure/swap.
- Base chips under-predict per-try cost of the 4B model at 4-8 tries (-20 to -32%).
- 8-vs-1 try cost: 5.5-5.7x.

## Summary of v2 (rule locked 17 Oct 21:05 IST)
| Mac | in/out of sample | v2 | baseline |
| M1 8GB | in-sample (rule derived here) | 17.6% | 84.3% |
| M5 Pro 16-core | out | 7.5% | 6.2% |
| M4 Pro 20-core | out | 7.7% | 18.3% |
| M2 8GB | out | 18.8% (14.8% w/o cliff pt) | 76.0% |
