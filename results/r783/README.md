# R783 | Is calibrating a cold constructor worth it?

**FAIL** for a 5% first-deployment saving. On an equal mix of the three R780 horizons and size mixes, the eight-example horizon rule cost 49.05 ms vs 33.62 ms for fixed compact. The paired ratio was 1.459 (95% interval 1.407–1.509). No archived timing labels or thresholds enter decisions. Old tasks serve only to exclude duplicates. Cold means a missing timing profile, with a running Python interpreter.

Method | Calibration ms | Warm ms | First deployment ms | Mean ms at ten deployments
---|---:|---:|---:|---:
Rare exact |0|34.70|34.70|34.70
Final slot |0|33.80|33.80|33.80
Explicit pairs |0|35.16|35.16|35.16
Compact |0|33.62|33.62|33.62
Horizon 8 |16.01|33.03|49.05|34.63
Size mix 8 |15.92|33.12|49.04|34.71
Regression 8 |16.02|33.58|49.60|35.19
Horizon 64 |40.30|32.81|73.11|36.84
Size mix 64 |40.24|32.77|73.01|36.79
Regression 64 |40.49|33.14|73.63|37.19

The eight-example horizon estimate crosses compact after 28 independent deployments sharing only the profile. This is a projection based on a 0.59 ms mean warm saving, not a guaranteed crossover. No universal winner between the fixed one-slot and compact arms is established. Reusing an in-memory index instead of rebuilding changes the calculation. A zero-cost hindsight selector would average 31.58 ms, leaving limited headroom here.

## Accounting and reproduction

[Protocol](../../research/R783.md) · [raw](runs.jsonl) · [summary](summary.json). First replayed the R776 tests and R779 count file. CPython 3.12.14, NumPy 2.3.5 float64 regression, integer masks, AMD EPYC 9V74 CPU 2, uncontrolled clock. Twelve independent profile seeds 7831–7842, each with 64 alternating size-eight and size-ten tasks. First eight shared. Each block also contributes one deployment each of 16, 112 and 320 new tasks with rotated size mixes. Independent position-based feasibility and answer checks agreed on all arms for 768 calibration and 5376 evaluation tasks (394 and 2678 feasible respectively). Vocabulary permutations excluded across splits.

Cold costs combine measured synthetic sampling, one setup and timed construction/verification for each calibration arm, fit, choice, common setup and the selected deployment's own setup and construction. This models one shared support per deployment. The harness creates a separate equivalent support while collecting calibration labels, without charging a second common setup. Excludes logging, imports, independent audit, orbit filtering and test input generation. Selection is scored by paired reuse of the chosen arm's readings. Five randomized test repeats, one calibration pass. See raw ns records. Summary ranges and medians are over 12 block averages. Resample whole blocks within the three rotations (four independent units each), 10000 draws seed 783. Intervals are conditional on this host and small block counts.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
taskset -c 2 python scripts/r783.py "$D/runs.jsonl"
taskset -c 2 python scripts/check_r783.py "$D"
```

Given the negative cold result, [R784–787](../r784/README.md) return to acquiring several simultaneous FAUSTUS-style collision rules.
