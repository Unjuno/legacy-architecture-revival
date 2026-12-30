# R138 four-mismatch stop — UNCERTAIN

[Registration](../../research/R138.md), code 69948b4. Synthetic development, 512 draws per block. Mean build ratio is adaptive divided by fixed, with paired 95% intervals.

|Seed|Fixed exact|Adaptive exact|Mean calls|Build ratio|Regression risk upper|
|---|---:|---:|---:|---|---:|
|13801|512|512|36.37|0.646 [0.619, 0.673]|0.718%|
|13802|511|511|37.22|0.674 [0.643, 0.711]|0.718%|
|13803|511|510|36.70|0.673 [0.647, 0.698]|1.0834%|

1425/1536 draws stopped early. Every block meets the time gate, the third misses the risk gate. No gains versus fixed. Keep 48 as reference. Mean construction including simulated responses and stopping fell from 10.14–11.03 to 6.55–7.43 ms. With shared execution time, projected savings are 31.6–34.6% at one batch of 64 strings, 7.9–9.9% at 100 and below 0.14% at 10000. No inference acceleration claim.

## Why the regression is easy to miss

Key 13803501 stopped at 37. Target 23117 had four mismatches and candidate 23687 had none. At 48 their counts were four and eight. Their empty-string answers differ (start state zero, acceptance masks 14 and 7), yet exact backward counting gives zero disagreements over all length-64 strings. Both transition tables take states 0 and 3 to 1 on either symbol, then 1 to 2 and 2 to either 0 or 3. Thus after any number of triples plus one symbol both are in accepting state 1. A fixed-length validation suite can miss a genuine language error regardless of sample size.

Post hoc paired replay on the same fixed traces is valid because the policies differ only in stopping. Gap four corrected all three R137 regressions at 7101 extra calls on those development draws. On R138 it used 7217 extra calls versus gap three and changed only key 13802199, a correction. Both gaps failed on 13803501. The paired.json changes list key, earlier call count and ID, later call count and ID. Next test a targeted distinguishing query against the runner-up before accepting the early stop, charging all calls within 48.

Dense audit verified 3072 routes, first stops, outputs and backward agreement. R137 timing and JSON conventions apply. Single thread, batch one, alternating order, integer inference, Xeon Platinum 8573C, Python 3.12.14, NumPy 2.3.5, uncontrolled clock. Shared setup through R128 exclusions 3.762 s. No training, power or separate peak RAM measurement. SciPy checked exact intervals. R137 default cost replay remained byte-identical.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
cc -O3 -shared -fPIC $d/r129.c -o /tmp/r138.so
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python $d/r137.py /tmp/r138.so /tmp/new138 --r138
python scripts/check_r137.py /tmp/new138 --r138 > /tmp/new138/audit.json
python scripts/r137_cost.py /tmp/new138 --r138
# Reads archived R137 and R138 fixed traces
python scripts/r138_paired.py
```
