# Pre-registration, 17 Oct 2026 21:05 IST (before any M5 Pro / Omkar timing data was seen)

v1 (locked 19:25, before M1 data): a,k scaled by memory-bandwidth ratio; c by fp16 TFLOPS ratio.
  M1 result: mean error 24.8% (weak by pre-set criteria), baseline 84.3%.

Post-hoc diagnosis on M1: per-try cost c does not scale with fp16 TFLOPS.
New rule, fixed now and to be tested unchanged on Omkar's M5 Pro (16-core GPU):
  v2  (PRIMARY):   a,k by bandwidth ratio; c by ratio of 4-bit-kernel per-try increment (q4_matvec b8-b1).
  v2b (SECONDARY): a by q4_matvec b1 ratio; c by q4 increment ratio; k by bandwidth ratio.
M1 numbers for v2/v2b are in-sample (fitted after seeing M1) and must be reported as such.
Success criteria unchanged: <=10% strong, 10-20% good, >20% weak.
