# R156 selected prefix — replication PASS for recovery

[Registration](../../research/R156.md), runner and audit ca59db9. Fresh synthetic development. Exact counts per 512. The first 12 questions are drawn per task (reference), uniform once per block, uniform within the frozen length sequence once per block, or selected once in R152. All routes then use 12 adaptive answers. Last column gives paired selected minus reference percentage points with 95% intervals.

|Seed|Reference|Fixed uniform|Length matched|Selected|Difference|
|---|---:|---:|---:|---:|---|
|15601|344|338|378|371|5.27 [1.56,8.98]|
|15602|340|346|367|391|9.96 [6.05,13.87]|
|15603|333|323|341|360|5.27 [1.76,8.79]|

Every block met the registered three-point gain and positive lower limit. Selected gained 197 and lost 92 versus reference. Use this frozen prefix as a strong classical control for this grammar. The selected minus length-matched differences were −1.37, +4.69 and +3.71 pp. Only one random length-matched panel per block was tested. Do not attribute the whole gain to greedy optimization. Next test multiple matched panels with panel-level uncertainty.

## When the advantage appears

In post hoc prefix.json, clean_median and clean_mean describe full-catalog counts agreeing with the target on all 12 noiseless answers. Medians fell from 77.5–97.5 to 29–30 with selection. Under noisy responses the target was among minimum-loss candidates in 832 selected versus 844 reference draws. Decoding immediately at 12 recovered 51 versus 47. The later adaptive steps corrected 1074 and broke three for selected, versus 970 and zero for reference. Hence 101 of 105 net additional successes arose after the prefix. This describes the paired trajectories and does not prove a single causal mechanism.

## Costs and audit

Selected/reference ratios of mean construction plus 64-string execution time were 0.990 [0.941,1.040], 1.011 [0.941,1.101], 1.023 [0.977,1.072]. No consistent speed advantage. Charging the 0.301 s R152 panel cost once, projected times at 10000 tasks span 35.37–38.37 s selected and 35.44–37.66 s reference. Shared setup through R128 exclusions took 3.976 s and is excluded from projections. No additional training. Single thread, integer CPU, batch one, rotated single measurements, uncontrolled clock, Xeon Platinum 8573C, Python 3.12.14, NumPy 2.3.5. Power and separate peak memory unmeasured.

Independent dense replay verified all 6144 routes including panel selection, answers, final structures, outputs and backward agreement. Audit time matrices give min, median, max rows with build including simulated answers, execution and total columns in µs. Contrasts give estimate, interval limits, and for accuracy gains and losses. Intervals condition on the actual panels and do not pool blocks.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
cc -O3 -shared -fPIC $d/r129.c -o /tmp/r156.so
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python $d/r156.py /tmp/r156.so /tmp/new156
OPENBLAS_NUM_THREADS=1 python scripts/check_r156.py /tmp/new156
OPENBLAS_NUM_THREADS=1 python scripts/r156_prefix.py /tmp/new156
```
