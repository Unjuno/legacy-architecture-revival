# R150 cross-graph voting — UNCERTAIN

[Registration](../../research/R150.md), runner 0c91c4a. Fresh synthetic development, 24 calls with independent 5% noise. Counts per 256 are correct transitions / equivalent languages. Primary paired transition differences in pp with 95% intervals.

|Seed|Equal|Cross-graph|Known rate|Cross-graph minus equal|
|---|---:|---:|---:|---:|
|15001|174 / 172|176 / 173|180 / 176|0.78 [−3.13,4.69]|
|15002|174 / 173|182 / 178|182 / 179|3.13 [0,6.64]|
|15003|173 / 167|179 / 173|178 / 175|2.34 [−1.17,5.86]|

Cross-graph changed 669 traces, gaining 40 and losing 24 graph recoveries. Language gains and losses were 35 and 23. The secondary known-rate policy recovered 530 languages versus 524 cross-graph and 512 equal. Cross-graph median build time of 6.10–6.32 ms exceeded 2.30–2.37 ms equal and 3.83–4.45 ms known rate. Keep equal as the low-cost reference. Grouping overhead is implementation dependent. Next isolate the final selector by holding observations fixed.

Dense replay independently counted same-graph pair disagreements, checked all 2304 paths, decoded IDs, outputs and length-64 counts. Audit differences list fraction, interval endpoints, gains and losses. Time matrix rows min, median, max and columns build including simulation, 64-string execution and sum in microseconds. Initial setup through R128 exclusions 2.898 s. Single-thread integer CPU, batch one, rotated single observations, Xeon Platinum 8573C, uncontrolled clock, Python 3.12.14, NumPy 2.3.5. No training, power or separate RAM measurement.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
cc -O3 -shared -fPIC $d/r129.c -o /tmp/r150.so
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python $d/r150.py /tmp/r150.so /tmp/new150
OPENBLAS_NUM_THREADS=1 python scripts/check_r150.py /tmp/new150
```
