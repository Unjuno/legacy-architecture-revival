# R143 exact arithmetic — UNCERTAIN

[Plan](../../research/R143.md), code 5d9d2a7. Synthetic development, exact-language successes per 256. Primary paired percentage point change from removing flooring at known 5% noise.

|Seed|Equal|Fit floor|Fit exact|Known floor|Known exact|Change [95%]|
|---|---:|---:|---:|---:|---:|---|
|14301|174|176|176|178|180|0.78 [−0.78, 2.34]|
|14302|189|196|196|192|193|0.39 [−0.78, 1.95]|
|14303|178|185|185|184|186|0.78 [0, 1.95]|

Seven gains and two regressions do not establish the two-point target. With estimated noise the five changed traces produced identical structures. With known noise 149 traces and 39 structures changed. Even with exact scores, changing from known to fitted noise changed 139 traces and 40 structures.

**Tie handling explains most known-rate divergence.** Post hoc comparison of the two selected words at their first differing step found 147 exact ties broken by flooring and two ties introduced by flooring. No strict preference reversed at that first step. With estimated noise there were three strict reversals and two introduced ties. This diagnoses divergence, not global optimality. Keep the fast equal baseline and floored calibrated comparator. Further precision tuning has weak empirical motivation. Next compare direct learned structural output with candidate decoding on identical noisy observations, charging generation and validation separately.

Measured construction plus 64-string execution summed across 768 draws in column order was 2.514, 3.814, 4.272, 3.908 and 4.202 s. Add 124 ms once for calibration and policy setup from archived answers, excluding historical collection. Shared setup through R128 exclusions took 3.667 s. Same attention-free DFA interpreter. No separate RAM or power measurement. Single thread, batch one, rotated single timings, Xeon Platinum 8573C, uncontrolled clock, Python 3.12.14, NumPy 2.3.5. Exact paths use Python integers, floored paths int64. Costs depend on implementation.

Independent dense replay checked 3840 routes with rational weights scaled by a common denominator, outputs, fit counts and backward agreement. R142 audit and cost conventions apply. Contrasts append counts of changed traces and selected IDs. R142 default cost replay stayed byte-identical.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
cc -O3 -shared -fPIC $d/r129.c -o /tmp/r143.so
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python $d/r143.py /tmp/r143.so /tmp/new143
python scripts/check_r143.py /tmp/new143
python scripts/r142_cost.py /tmp/new143 --r143
python scripts/r143_ties.py /tmp/new143
```
