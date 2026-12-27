# R132 short initial questions

**UNCERTAIN** under [R132](../../research/R132.md) at c6abb89, with a [pre-sampling failure](../r132/failure.txt) corrected at 0a1804e. Each synthetic block samples 256 targets, with paired 5% flips by step. Both arms use 12 initial questions then 12 adaptive questions with 128 voters. Short asks all seven strings through length two and the first five longer strings in the random initial sample.

|Seed|Random exact|Short exact|Short minus random pp [95% CI]|Gains / losses|Random / short length-64 agreement|
|---|---:|---:|---|---|---|
|13201|168|178|3.91 [−1.56,8.98]|29 / 19|93.49 / 93.16%|
|13202|185|183|−0.78 [−5.47,3.91]|17 / 19|95.21 / 94.66%|
|13203|182|186|1.56 [−3.91,6.64]|26 / 22|94.14 / 94.09%|

Short witnesses in R131 did not predict a consistent five-point benefit from asking short questions early. Exact recovery gained 12 cases overall but uniform length-64 point estimates fell in each block. Retain random initialization as reference. Dense replay and backward counts verified 1536 routes using the shared R110 grammar. Audit arrays store exact count, length-64 agreement, median acquisition and 64-word execution in µs. Differences store mean, interval and gains/losses. Single CPU thread, integer buckets, batch one, clock uncontrolled, Xeon Platinum 8573C, Python 3.12.14, NumPy 2.3.5. Setup 4.05 s excluded. Use R130 dependencies and archives including R130.

```sh
cc -O3 -shared -fPIC experiments/faustus_minimal/dfa_reconstruction/r129.c -o /tmp/r131.so
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python experiments/faustus_minimal/dfa_reconstruction/r132.py /tmp/r131.so /tmp/new132
python scripts/check_r132.py /tmp/new132
```
