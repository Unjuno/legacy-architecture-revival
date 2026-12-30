# R467 · Reuse on fresh observations with exact classical controls

[Protocol](../../research/R467.md) c3e4677 · [Collection](meta.json)
2567740 · [Raw](runs.jsonl) · [Paired estimates](summary.json)
723f53f · [Prior projection](../r466/README.md)
## Results

D wins against both controls only on 16 fresh blocks. Savings
below are paired ms per lifetime after training, with adjusted
intervals. Positive favors D. Wins are against C over 24 fits.

|Stream and blocks|S minus D|C minus D|Wins|H09|
|---|---:|---:|---:|---|
|Fresh 4|14.96 [8.81,20.83]|−12.19 [−17.66,−7.08]|2|FAIL|
|Fresh 16|159.28 [139.47,178.61]|55.37 [37.81,73.37]|23|PASS|
|Slots 4|−13.62 [−19.15,−8.36]|−29.01 [−34.86,−23.31]|0|FAIL|
|Slots 16|3.47 [−13.28,19.41]|−50.87 [−67.85,−34.94]|1|FAIL|

R466's four-block projection held against S on fresh inputs.
Changing only the classical scorer reversed that decision. At
16 fresh blocks D saves about 0.13% of C's 43711 ms total.
Mean median planning falls from 183.92 to 12.79 ms, enough to
cover 32.79 ms of training and 82.32 ms more external work.
With slots C needs only 70.34 ms of planning. Even before D's
30.39 ms fit, the planning advantage over D's 8.54 ms cannot
cover D's 83.39 ms extra modeled observations. These are distinct
workloads, so the between-stream contrast does not isolate caching.
Next replay the same slot stream with caching disabled to separate
input mix, repeated width errors and lookup benefits.

All 768 blocks passed checks (3145728 requests per policy before
timing repeats). The audit independently computed first decisive
prefixes, rounded to each saved width, and verified charged work,
answers, slot permutations and fresh specification separation.
Both boundary and scoring unit tests passed.


## What changed

Each of 24 R466 CART fits is reconstructed from its original training
seed. The deployed fit is the last of three deterministic builds.
Every build must reproduce all 4096 prior uniform width predictions.
Each alternative starts cold. One build per repeat pays for all
subsequent blocks. Each 4096-row block has a new independent tape.
Fresh streams also draw new rates and prices. In slot streams the
first 2048 identifiers recur in shuffled order from block two.
Callers supply these keys. All arms cache exactly those integer
widths and pay for copy and gather. No reply or outcome reuse.
The 16-block stream includes the four-block prefix.

S enumerates 16 widths via R466 powers and stride sums.
C evaluates the same objective with cumulative products of failure
probabilities and sums of success odds. At prefix j their product
gives the probability of exactly one success. Add the zero-success
probability only for j below 79. Multiply this survival vector
by two 80 × 16 coefficient matrices for probe and round counts.
A column for width d charges one round and min(d,80−j) probes at
each multiple j of d. D predicts d directly with a depth-eight
CART and has no per-probe model call. All three sort the more
promising block first and use the R466 fixed executor. D still
requires its model for fresh specifications.

## Reproduction and units

Run from repo root on Linux with R466 archives and [versions](meta.json).

```sh
python scripts/test_r467.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python scripts/r467.py /tmp/new467
python scripts/report_r467.py /tmp/new467
```

For analysis only, copy runs.jsonl and all NPZ files to a fresh
directory and run the last command there. NPZ axes are block,
policy (S and D), request. C equals S by collection assertion.
Raw triples are planning ns, execution including answer check ns
and probe equivalents. Build entries are ns. Summary stages are
build, planning, execution and modeled observation charge in ms.
Separate stage medians need not sum to median total. Median paired
contrasts are formed before averaging fits. Resample fit IDs jointly
20000 times with eight 99.375% intervals targeting family 95%.

One Xeon Platinum 8573C core 0, unmanaged reported 2300 MHz, single
thread, NumPy float64, sklearn float32 prediction inputs. Three
shuffled trials. Timing excludes generation of synthetic workloads,
imports and audit. Hardware load uncontrolled, small unit tests ran
on core 1 during collection. External work at 40 µs per equivalent
is a model. Physical external latency, RAM and energy unmeasured.
No semantic task, teacher H2 or global inference.
