# R702–704 | Detecting drift and reusing compiled rankings

[R702 design](../../research/R702.md) · [R703 design](../../research/R703.md) · [paired replay](../r703/report.json) · [R704 design](../../research/R704.md) · [compiled bank](../r704/)

Synthetic collision-rule induction continues [R699](../r699/README.md). The learner knows two asymmetric regimes from R696. An independent panel contains equal numbers of known positive and negative controls. Reject both frozen tables only when both exact likelihood-ratio tests reject. Then fit the two rates with Laplace smoothing and compile an R698 ordinal table. Each task still has eight observations and one perfect verification of the first candidate. No external model runs downstream.

## Detection and recovery

R702 PASS. Exact independent-binomial enumeration gave 94.22–96.48% rejection at 128 controls for the new 20%/20% channel across five fits. At 32 controls the range was 9.01–17.04%. Maximum false rejection over known regimes was 2.91% at 128. Independent SciPy mass and tail checks reproduced every decision byte.

|Miss / false alarm|Rejected /500|Forced|Always rebuild|Gated rebuild|Matches|True rates|
|---|---:|---:|---:|---:|---:|---:|
|35% / 5%|14|7183|7209|7182|7114|7183|
|5% / 35%|18|6633|6573|6633|5535|6634|
|20% / 20%|484|6098|6375|6372|6329|6329|
|45% / 45%|500|1922|1801|1801|1884|1884|
|75% / 65%|500|166|4476|4476|221|4559|

Exact recoveries per 10000 tasks, grouped in 500 calibration episodes per regime. The six counts in the audit file are rejected, forced, rebuilt, matches, true rates and gated. Gated outputs select between the two measured arms on the same evidence. True rates are a diagnostic, not an exact accuracy ceiling under ties and the self-pair test shift.

R703 overall UNCERTAIN. At 20%/20%, gating gained 2.74 points over forced routing [2.09, 3.39], PASS. Against simple agreement it gained only 0.43 points descriptively. The known miss-heavy regime passed retention. The alarm-heavy regime had zero episode differences so the registered interval rule is inconclusive. Intervals are paired episode percentiles at 98.333%. Detection did not imply utility. In the near-random channel all episodes rejected but rebuilding lost 121 recoveries. In the inverted channel the known scorers had the wrong orientation. Rebuilding gained 4310 recoveries while still missing more than half the targets.

## R704 — Finite table sharing

PASS. For 64 positive and 64 negative controls, each error count ranges from 0 to 64. All 4225 count pairs produced only 47 distinct 729-byte ranking tables. The [index](../r704/index) maps offset 65 times misses plus false alarms to a one-byte ID. Read 729 bytes from the [bank](../r704/bank) at 729 times that ID. Exact byte sharing preserved all 50000 rebuilt decisions. Total payload 38488 bytes versus 3080025 bytes unshared, 1458 bytes for two fixed tables or 729 bytes for a single current table. Rejection logic is separate.

Initial construction took 1.023 s. Median lookup and slice took 791 ns versus 220087 ns for the prior rebuild measurement. Estimated crossover is 4667 rebuilds, dividing compilation time by median savings and rounding up. The timing series are separate and exclude collecting labels, loading the bank and serving tasks. Count actual rebuilds, not every inference, toward recovery. Prefer on-demand compilation for few changes. No teacher speed or RAM claim.

## Reproduction

Python 3.12.14, NumPy, SciPy, scikit-learn, CPU 2, single thread, host clock uncontrolled. Fixed fits from R696, new R703 streams 70301–5. These are synthetic results under independent controls and a fixed error rate per episode. Next test whether a gate based on estimated downstream utility can abstain in near-random regimes on fresh streams.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D/702" "$D/703" "$D/704"
taskset -c 2 python scripts/r702.py "$D/702"
# R703 consumes the published R702 tables. R704 replays the published R703 tapes.
taskset -c 2 python scripts/r703.py "$D/703"
python scripts/check_r703.py "$D/703"
python scripts/check_r703.py results/r703
taskset -c 2 python scripts/r704.py "$D/704"
taskset -c 2 python scripts/r704.py results/r704
```
