# R152 reusable panels — FAIL on quality

[Plan](../../research/R152.md), code d22dc51. Synthetic development. Counts of equivalent languages per 256, paired panel minus active percentage points and panel/active mean time ratios with 95% intervals.

|Seed|Active|Selected|Uniform|Accuracy difference|Time ratio|
|---|---:|---:|---:|---|---|
|15201|174|106|81|−26.56 [−32.81,−20.31]|0.453 [0.412,0.497]|
|15202|161|96|64|−25.39 [−32.03,−18.75]|0.435 [0.398,0.474]|
|15203|167|100|80|−26.17 [−32.81,−19.53]|0.440 [0.406,0.476]|

Selection helped relative to random fixed panels (77 net recoveries), but replacing adaptive calls lost 200 net. Build plus execution met the speed criterion before amortization. Do not infer quality-matched payback. Panel selection took 0.301 s. Including it once, 100 tasks project to 0.469–0.479 s selected versus 0.380–0.393 s active. At 10000 tasks these become 17.02–18.04 versus 38.02–39.31 s. Shared catalog/table through R128 exclusions 4.018 s excluded from both projections. Prior training target IDs reused. No new human labels.

Dense replay checked all 2304 routes, outputs, backward counts and panel construction via residual collisions. Time matrix rows min, median, max, columns build including simulated calls, 64-string execution, sum in µs. Contrasts give point estimate, limits, plus gains and losses for accuracy. Single CPU thread, batch one, rotated single measurements, integer online votes, exact integer-valued float64 offline counts, Xeon Platinum 8573C, uncontrolled clock, Python 3.12.14, NumPy 2.3.5. No separate RAM or power measurement. Next quantify collisions and optimal decoding at fixed questions.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
cc -O3 -shared -fPIC $d/r129.c -o /tmp/r152.so
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python $d/r152.py /tmp/r152.so /tmp/new152
OPENBLAS_NUM_THREADS=1 python scripts/check_r152.py /tmp/new152
```
