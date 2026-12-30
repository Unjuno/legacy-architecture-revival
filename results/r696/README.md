# R696–698 | Which part of a noisy rule generator needs learning?

[R696 protocol](../../research/R696.md) · [paired audit](report.json) · [R697 protocol](../../research/R697.md) · [table timings](../r697/report.json) · [R698 protocol](../../research/R698.md) · [bit timings](../r698/report.json)

## Noisy collision evidence

Following [R694](../r694/README.md), the training generator supplies mixed pairs and evaluation holds out the five self pairs. Each task supplies eight noisy firing observations to every scorer. All methods rank the same 15 legal rules. One perfect check accepts the first suggestion or triggers fallback to the second. This makes exact recovery equal to top-two coverage. All direct and selected rules were compiled and exercised on the 15 two-marker probes. The executor uses no model. This is a synthetic single-rule experiment, with no human semantic labels.

|Miss / false alarm|Matches|Learned logistic|Fitted likelihood|Known rates|Fitted opposite channel|
|---|---:|---:|---:|---:|---:|
|35% / 5%|1795|1768|1793|1793|1675|
|5% / 35%|1344|1611|1634|1634|1054|
|10% / 10%|2093|2040|2040|2093|2040|

Each cell is exact after one check out of 2500. Training and evaluation streams are separate. Channels reuse bags, tie order and uniforms. Estimated rates use the known clean training rules. Because the held family has a different firing distribution, likelihood with known rates is a reference, not an accuracy ceiling. Even a small estimated asymmetry can change ties.

With frequent false alarms, logistic gained 10.68 points over matches [9.04,12.42], PASS. With frequent misses it lost 1.08 [−2.68,0.56], FAIL. Against fitted likelihood the respective differences were −0.92 [−1.44,−0.44] and −1.00 [−1.64,−0.40]. Both are UNCERTAIN for retention within one point. These are paired 98.75% intervals conditional on training seed and held rule. In the false-alarm channel the fitted scorer fell from 1634 to 1054 when calibrated on the opposite regime. Check calibration before transferring weights.

## Compilation and cost

A fixed eight-observation task allows a 729-byte ordinal table indexed by observed positives, candidate firings and joint positives. R697 preserved rankings but reached only 1.46–1.48×, FAIL. R698 also represents each shape by two eight-bit masks marking presence and repeated presence. Pair membership reduces to bitwise intersection or the repeated mask. Population counts then supply the same table indices. Full rankings matched on every replay. The independent audit checked every feature-derived index and archived top four.

Across 15 seed-channel blocks, the R698 median of task medians was 33.17 µs for floating point and 6.83 µs for bitsets. Ratios ranged from 4.74 to 4.93, PASS. Table setup median was 272 µs. The [estimated first cheaper use](../r698/audit.json) ranged from 9 to 26, obtained by dividing setup by the median saving and rounding down then adding one. Common likelihood fitting and task synthesis cancel in this comparison. Timing includes feature preparation, ranking, one binary check and compilation of the selected rule. It excludes downstream execution and audit. This result depends on small fixed inputs, Python dispatch and repeated use of one calibration. No inference speedup over a neural teacher, energy or peak RSS claim.

Use fitted likelihood with bitsets for repeated tasks at stable asymmetric rates. Next vary rates after calibration and test whether a small calibration sample can detect drift before unchecked fallback causes errors.

## Reproduction

Python 3.12.14, scikit-learn 1.8.0, NumPy, CPU 2, one task per call, float64 training, Python integer masks. R696 measures each arm once per task in shuffled order. R697–698 alternate methods three times per task after warmup. Raw times are ns. Timing replays use the committed R696 observations. Use fresh directories.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D/696" "$D/697" "$D/698"
taskset -c 2 python scripts/r696.py "$D/696"
python scripts/check_r696.py "$D/696"
taskset -c 2 python scripts/r697.py "$D/697"
taskset -c 2 python scripts/r697.py "$D/698" --bits
python scripts/check_r696.py results/r696
python scripts/check_r698.py
```
