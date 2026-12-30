# Predictive evidence recovers most of the decoder gap

[R713 protocol](../../research/R713.md) · [quality](report.json) · [R714 protocol](../../research/R714.md) · [timing](../r714/report.json)

Following [R712](../r712/README.md), we froze the moment-based classifiers and trained a second set on the same 500 synthetic panels per seed. Only the 20 context slots changed. Ten hold joint posterior mass over noise regime and self versus distinct key, ten are zero. This preserves nominal parameter count and initialization but reduces active inputs. For each candidate, multiply its likelihood under each regime by the mass for its type divided by the number of keys of that type, then sum over regimes. This gives the analytic single-query ranking because keys are uniform within type. The ten probabilities preserve everything needed for that calculation under the assumed model. They do not preserve the raw observations.

|Readout on 15,000 fresh queries|Exact key|Correct unseen firing|
|---|---:|---:|
|Frozen moment classifier|7021|11765|
|Predictive classifier|7398|11977|
|Analytic mixture|7521|12054|

R713 PASS. Replacing moments corrected 904 rule choices and broke 527, gaining 2.51 points (paired 95% interval 2.05–2.98). Firing gained 212 net (693 corrected, 481 broken). All five fits improved. The comparison includes knowledge of the generative model, different input scales and changed optimization. It does not prove that information loss alone caused the earlier deficit. Four of five new fits reached the cap. Mean preparation and fitting took 1.305 and 4.775 seconds respectively. The frozen baseline's costs are recorded in R712.

R714 FAIL. On the same cases the predictive classifier trailed analytic ranking by 0.82 points. This meets the descriptive quality tolerance. It took 467.42 versus 425.47 µs per episode on average, with neural/analytic mean ratios 1.051–1.152 across seeds. No observed online savings to repay training. Both paths compute the full posterior before ranking. This is a readout comparison, not an optimized cross-study latency comparison. Prefer the analytic rule selector for this finite grammar. Next test a cheaper estimator that bypasses posterior construction on new noise families. No H2, peak RAM or teacher-speed conclusion.

## Replay

R713 generation 94076c6f, R714 9a807c2c. Same stack as R712 (CPython 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0, AMD EPYC 9V74 CPU 2, uncontrolled clock, one thread, uint8 counts and binary64). R713 uses archived R712 weights, training seeds 71201–5 plus 100000 for panels and evaluation seeds 71301–5. The checker uses beta integrals, dense counts, archived weights and explicit pair membership. A first check started before the final tape existed and stopped on missing 71305. Full replay passed after training finished.

R714 uses the archived R713 tapes. Each episode includes 32 calibration and 20 query tasks, compilation and one execution per rule. Three alternating repetitions, median elapsed ns per episode plus 1/150 of table setup, excluding process startup, weight loading and simulation. Both methods matched their own archived outputs on every repetition.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D/713" "$D/714"
taskset -c 2 python scripts/r713.py "$D/713"
python scripts/check_r713.py "$D/713"
taskset -c 2 python scripts/r714.py "$D/714"
python scripts/check_r714.py "$D/714"
python scripts/check_r713.py results/r713
python scripts/check_r714.py results/r714
```
