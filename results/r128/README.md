# R128 intermediate committee sizes

**FAIL for 32 versus 128 on speed** under the [registered screen](../../research/R128.md) at c1ced22. Exact recovery differences were −1.17, −2.34 and +0.39 pp in seed order. Every accuracy interval includes the −1 pp margin. Peak RSS differences were −36, −40 and +32 KiB. This single process reading per cell cannot resolve a memory advantage.

Each block has 256 synthetic development targets, 24 queries and 5% independent flips by step. The three blocks cover 765 distinct targets. Times are medians over tasks after taking each task's median of three rounds. Speed is the median paired ratio of 128 time to candidate time with paired 95% intervals.

|Seed|Voters|Exact|ms|Speed [95%]|Peak KiB|
|---|---:|---:|---:|---|---:|
|12801|16|165|3.53|1.75 [1.66, 1.83]|163352|
|12801|32|170|6.77|0.88 [0.81, 0.96]|163172|
|12801|64|175|7.01|0.82 [0.78, 0.90]|162924|
|12801|128|173|6.04|baseline|163208|
|12802|16|163|2.98|2.48 [2.33, 2.77]|163076|
|12802|32|165|5.56|1.38 [1.26, 1.44]|163164|
|12802|64|169|6.15|1.25 [1.18, 1.30]|163228|
|12802|128|171|7.62|baseline|163204|
|12803|16|173|2.98|2.43 [2.26, 2.58]|163016|
|12803|32|178|4.43|1.59 [1.54, 1.67]|163288|
|12803|64|179|5.99|1.20 [1.15, 1.24]|163220|
|12803|128|177|7.18|baseline|163256|

The secondary 16 arm lost 8, 8 and 4 cases. The 64 arm changed by +2, −2 and +2 but never reached twice the speed. R127 switches extraction at 16 IDs. A smaller vote set can still pay to unpack a full bucket. Timing also varies across sequential processes. Task bootstrap intervals omit between-process variation. These are implementation results for classical acquisition with a simulated oracle. The broader teacher transfer objective remains open.

Independent dense replay checked all 3072 routes via stable sorting, variance maximization, noise replay and product equivalence using the shared catalog. Raw rows contain target ID, chosen ID, query and answer pairs, and three elapsed times in ns. Audit arrays hold point, lower and upper limits. CPU total 133.11 s across workers through scoring. Setup 3.12–5.38 s per worker excluded from acquisition times but included in process peak RSS along with catalog construction and retained rows. Xeon Platinum 8573C, clock uncontrolled, Python 3.12.14, NumPy 2.3.5, integer bitsets and int32 votes, batch one. Use R110 dependencies and R122–124 archives.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python experiments/faustus_minimal/dfa_reconstruction/r128.py /tmp/new128
python scripts/check_r128.py /tmp/new128
```
