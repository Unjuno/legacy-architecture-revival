# R136 noisy answer budget — H03 development PASS

[Registered plan](../../research/R136.md), frozen runner 5dc412d. Equal votes over 128 candidates, 5% independent flips. Each row has 256 synthetic targets. Exact recovery counts and paired 95% percentile intervals in percentage points.

|Seed|24|34|48|34 minus 24|
|---|---:|---:|---:|---|
|13601|181|239|255|22.66 [17.58, 27.73]|
|13602|160|241|254|31.64 [25.78, 37.50]|
|13603|174|248|254|28.91 [23.44, 34.77]|

Ten extra answers corrected 215 structures and broke two. Every lower bound exceeds ten points. Fourteen further answers corrected 36 and broke one. The descriptive 763/768 at 48 calls is not a lower confidence guarantee of 99%. This isolates answer supply at fixed policy with increased compute. It says nothing about historical failure or comparative teacher efficiency.

Median construction including simulated responses ranged across blocks from 2.54–2.82 ms at 24, 5.46–5.55 at 34 and 9.89–10.33 at 48. Median execution of 64 strings stayed around 151–154 µs. The same four-state executor runs with no generator. Shared setup through R128 exclusions took 4.096 s. No fit. Batch one, rotated single measurements, uncontrolled clock, Xeon Platinum 8573C, Python 3.12.14, NumPy 2.3.5, integer operations, one thread. No separate RAM or power measurements. No extrapolation to real answer costs.

Dense audit replayed all 2304 prefixes, decoder choices, answers, outputs and backward agreement counts. In audit.json the us matrix rows are min, median, max and columns are build, execution, their sum. Differences give mean, interval endpoints, gains and losses. Post hoc errors.json shows that the sample of 64 uniform length-64 strings missed 38/253, 17/40 and 3/5 wrong structures respectively. At 48 calls one error is invisible even across all length-64 strings. Expected errors per 10000 use exact disagreement counts averaged over targets. Keep product equivalence as primary. Next compare adaptive stopping using mismatch margins against fixed 48, charging stopping overhead.

Run from root with prior results present and fresh output directory.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
cc -O3 -shared -fPIC $d/r129.c -o /tmp/r136.so
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python $d/r136.py /tmp/r136.so /tmp/new136
python scripts/check_r136.py /tmp/new136
python scripts/r136_errors.py /tmp/new136
```
