# R137 stopping by mismatch gap — UNCERTAIN

[Registered plan](../../research/R137.md), runner and checker 49f0e61. Synthetic development, 512 paired draws with replacement per seed. First stop at gap three from call 24, cap 48. Exact counts, mean calls and ratio of mean construction times with paired 95% intervals.

|Seed|Fixed|Adaptive|Calls|Adaptive / fixed|
|---|---:|---:|---:|---|
|13701|506|505|32.30|0.539 [0.513, 0.565]|
|13702|512|511|32.59|0.542 [0.518, 0.567]|
|13703|512|511|32.11|0.516 [0.492, 0.539]|

Each block lost one correct structure and gained none. The exact 95% interval for the probability of a regression on a random task is 0.00494% to 1.08337% per block. This misses the 1% upper limit despite meeting the time requirement. Keep fixed 48 as reference. Do not pool blocks to change the decision. Regression keys 13701188, 13702373 and 13703052 identify raw counterexamples. A large pairwise margin cannot exclude a misleading series of answers.

Dense replay verified 3072 routes including first stop, decoder, outputs and backward agreement. SciPy 1.17.0 independently checked binomial limits. Audit us rows are min, median and max with columns build, execution and sum in microseconds. Calls list min, mean and max. Alternating single measurements include simulation and stopping. One thread, batch one, Xeon Platinum 8573C, uncontrolled clock, Python 3.12.14, NumPy 2.3.5, integer inference. Shared setup through R128 exclusions 3.631 s. No fit, peak RAM and energy unmeasured.

Post hoc cost.json projects mean construction plus repetitions of a 64-string batch in ms. Both arms use the same DFA interpreter. Holding batch time at the average across arms to isolate construction savings gives 44.6–47.3% savings at one batch, 12.5–13.5% at 100, and below 0.19% at 10000. These are projections excluding shared setup, not repeated service measurements. A construction benefit matters most for frequent rebuilds. No teacher speed claim. Next compare a stricter gap of four on fresh tasks with the same limits.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
cc -O3 -shared -fPIC $d/r129.c -o /tmp/r137.so
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python $d/r137.py /tmp/r137.so /tmp/new137
python scripts/check_r137.py /tmp/new137 > /tmp/new137/audit.json
python scripts/r137_cost.py /tmp/new137
```
