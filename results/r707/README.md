# Recovering and compiling a population prior

Following [R706](../r705/README.md), we changed the prior over 15 unordered marker pairs while retaining the collision executor. This synthetic pilot tests acquisition of a single population statistic. It does not reconstruct historical FAUSTUS or test new vocabulary.

## [R707 protocol](../../research/R707.md) and [results](report.json)

Each of 750 episodes supplies 32 calibration tasks with noisy firing observations but no rule labels. The classical integrator knows the mixture family. The neural regressor learns from 600 additional labeled panels per fit. Only their estimated self-pair probability changes the ranking prior. A perfect binary check of the first rule permits fallback to the second, so recovery measures top-two inclusion. This check uses evaluation truth as a simulated verifier and has no established deployment cost.

|Self probability|Fixed|Integrated|MLP|Known probability diagnostic|
|---|---:|---:|---:|---:|
|.05|1888|2017|2003|2053|
|.25|1879|1861|1847|1908|
|.50|1904|1940|1880|1985|
|.75|1880|2114|2081|2121|
|.95|1855|2446|2417|2465|
|Total / 15000|9406|10378|10228|10532|

H1 PASS for this mixture. Integration gained 6.48 percentage points (paired 97.5% interval 5.85 to 7.11). The neural improvement diagnostic FAIL at a required +1 point, observed −1.00 (−1.42 to −0.59). This tests one component of H3. H2 and whole-system H3 remain NOT_RUN here. At .25 the fixed prior is already close and estimated priors lost ground. The .95 stratum contributed 591 of 972 net gains. Even supplying the true rate leaves 4,468 misses. A population statistic cannot resolve all ambiguity in eight noisy observations.

Median shared feature extraction took 1.197 ms per panel versus 0.034 ms for integration or 0.435 ms for neural prediction. These timings exclude offline training. The checker independently expands the likelihood polynomial and replays pair firing.

## [R708 protocol](../../research/R708.md) and [results](../r708/report.json)

With symmetric error probability .2 each additional match multiplies likelihood by four. For self probability p strictly between zero and one, a self key gets prior odds 2p/(1−p) relative to a distinct key. Eight observations give integer match differences from −8 to 8. Comparing the odds against those 17 powers of four yields 35 ordered regions including ties. One signed byte represents the shift in doubled match counts. It encodes only the prior, excludes the shared lookup table and cannot recover calibrated probabilities.

Exactness and original-loop speed PASS. All ranks agreed across 15,000 inputs and rational boundary tests passed. Only five codes occurred. Three rotating repetitions per input yielded about 8.6× versus dense scoring but only 1.045–1.049× versus floating point on the same bitsets. These are local scoring and compilation ratios on reused data.

Post hoc cost check, summing per-task medians over 20 tasks and adding one measured byte encoding per episode, gives seed medians of 226–233 µs for byte versus 170–174 µs for float (rounded). This excludes common calibration, table initialization and unmeasured float offset setup. The rational conversion alone took 63–68 µs by seed median. Prefer float bitsets at this reuse level. No teacher, energy, memory or complete deployment comparison. Next vary assumed noise independently of actual noise before relying on exact bins.

## Replay

AMD EPYC 9V74, CPU 2, uncontrolled clock, batch one, CPython 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0, binary64 and Python integers. Seeds 70701–70705. Code snapshots 2fe6f2bf and 397d6174. Use fresh directories for timing. R708 reads the committed R707 tapes.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D/707" "$D/708"
taskset -c 2 python scripts/r707.py "$D/707"
python scripts/check_r707.py "$D/707"
taskset -c 2 python scripts/r708.py "$D/708"
python -S scripts/check_r708.py "$D/708"
python scripts/check_r707.py results/r707
python -S scripts/check_r708.py results/r708
python -S scripts/cost_r708.py results/r708
```
