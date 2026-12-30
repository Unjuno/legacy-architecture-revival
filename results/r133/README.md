# R133 forced repeats under noisy membership

**Keep unrestricted acquisition.** With 24 answers, continuing R132's 128-voter rule recovered 527/768 targets, forcing four high-disagreement repeats recovered 400 and forcing four uniform repeats recovered 385. The [registered](../../research/R133.md) primary five-point gain over uniform repeats is UNCERTAIN. The unrestricted comparator was descriptive.

|Seed|Continue|Split|Uniform|Split minus uniform pp [95% CI]|Split minus continue pp [95% CI]|
|---|---:|---:|---:|---|---|
|13301|180|134|131|1.17 [−1.95,4.69]|−17.97 [−23.44,−12.89]|
|13302|179|144|137|2.73 [−0.39,5.86]|−13.67 [−18.36,−8.98]|
|13303|168|122|117|1.95 [−1.95,5.86]|−17.97 [−23.44,−12.89]|

Within each 256-target development block, all three arms share 20 questions and the 5% flip stream by step. Split maximizes vote disagreement among previously asked words without repeating the same word twice in the last four. Continue permits repeats. Relative to continue, split gained 13 cases and lost 140. A post-hoc count of continue traces with disjoint word sets in steps 1–20 and 21–24 was 227, 212 and 211. This is consistent with an opportunity cost of mandatory repetition. It cannot rule out selective repetition or establish effects under correlated noise.

Uniform length-64 agreement ranged from 93.74–95.04% for continue, 90.55–92.10% for split and 88.69–90.93% for uniform. Median construction times were respectively 2.61–2.91, 2.67–2.72 and 2.33–2.62 ms. All use the same shortlist computation even for uniform repeats. Median execution of 64 strings took 149–153 µs. Rotated order, one measurement per route, batch one, CPU integer operations, clock uncontrolled. Xeon Platinum 8573C, Python 3.12.14, NumPy 2.3.5. Initial setup through R128 exclusions took 4.44 s, before later exclusions. No model fit.

Frozen at 2dee646. Dense replay checked 2304 routes including shared prefixes, answers, choices, structures and backward agreement counts. Audit arrays report exact count, length-64 agreement, median construction and execution µs. Contrasts give split minus named arm, interval, gains and losses. Raw traces include word IDs, answers, outputs and nanoseconds. Use R132 dependencies and archived inputs including R132b from repository root.

```sh
cc -O3 -shared -fPIC experiments/faustus_minimal/dfa_reconstruction/r129.c -o /tmp/r133.so
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python experiments/faustus_minimal/dfa_reconstruction/r133.py /tmp/r133.so /tmp/new133
python scripts/check_r133.py /tmp/new133
```
