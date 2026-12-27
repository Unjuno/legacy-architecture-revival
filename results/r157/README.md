# R157 controlling question lengths — UNCERTAIN

[Plan](../../research/R157.md), frozen runner and checker 1bc78ea. Fresh synthetic development. Each block uses the same 256 tasks with the frozen R152 prefix and eight new random prefixes matched on the length of every word. All nine receive 12 adaptive follow-ups. Counts are equivalent languages, contrasts in percentage points.

|Seed|Selected|Control mean [range]|Selected minus mean [crossed 95% interval]|
|---|---:|---:|---:|
|15701|190|179.75 [172,186]|4.00 [−0.24,8.20]|
|15702|187|177.75 [166,184]|3.61 [−0.49,7.67]|
|15703|195|188.00 [183,192]|2.73 [−1.22,6.54]|

Descriptive recovery was 572/768 (74.48%) versus 4364/6144 (71.03%). The selected set led all 24 panel comparisons. They reuse tasks and the same selected prefix, so they do not represent 24 independent wins. Each crossed interval includes zero and the third estimate falls below three points. Retain the frozen prefix as a comparator. R156 demonstrated a gain over random starts, while selection beyond length composition remains unresolved.

Post hoc, the selected prefix left 8363 unordered pairs of training languages with identical clean answers versus 11408–29868 for matched controls. It was optimized on those training targets. These counts cannot establish that fewer collisions caused the downstream improvement. Next test a length-only reusable schedule and the frozen prefix under a shifted noise rate to check robustness before investing in learned panel generation.

Dense replay verified all 6912 traces, minimum-loss outputs, sampled executions and length-64 agreement. An independent direct Cartesian implementation reproduced the three bootstrap intervals exactly. Audit contrast fields are mean, limits, paired gains and losses across control comparisons. Time matrices list min, median, max rows for build, execution and total µs. Selected median total was 2.29–2.81 ms. Offline projections charge the archived 0.301 s panel cost once, excluding shared setup (3.739 s through R128 exclusions). No new fit or power or peak RAM measurements. Single thread, integer online CPU, batch one, rotated single timings, Xeon Platinum 8573C, uncontrolled clock, Python 3.12.14, NumPy 2.3.5.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
cc -O3 -shared -fPIC $d/r129.c -o /tmp/r157.so
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python $d/r157.py /tmp/r157.so /tmp/new157
python scripts/check_r157.py /tmp/new157
python scripts/r157_collisions.py /tmp/new157
```
