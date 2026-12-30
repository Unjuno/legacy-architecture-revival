# R884 | Predicting answers vs generating collision cutoffs

[Prospective protocol](../../research/R884.md) · [Runner](../../scripts/r884.py) · [Independent replay](../../scripts/check_r884.py)

Use the fitted posterior when the R854 shared prior is credible.
Direct Boolean prediction did not demonstrate a 0.25 pp gain over
scalar prediction. Under broken dependence the midpoint had the
highest observed practical accuracy and lowest median time.

## What changed

The R854 scalar MLP maps three signed probes per type and their pooled
context to a rounded cutoff in 1..6. A multilabel MLP predicts the
five self-collision answers for degrees 1..5 instead. Zero always fails
and degrees >=6 always pass. Extract converts these outputs to the
first positive degree, default six. Project clips scalar outputs to
the observed feasible interval. Both networks see identical synthetic
tasks with equivalent labels. Both retain exact cross-edge logic and
packed disjunction from experiments/faustus_minimal/output_masks.py.
This tests the uncertain component, not a neural replacement of all
reasoning. Grammar and graph size generalization are limited to training
on seven types and testing on twelve with a shared probe vocabulary.

12 independent training seeds × 48 graphs per condition × 175 triples.
Mean seed accuracy on repeated-type triples only (39,917 correlated,
39,816 independent). Whole-task latency in microseconds is the pooled
median of three-trial medians across both conditions, including feature
encoding, acquisition, compilation and 175 answers as one integer.
Inputs are resident. No retrieval service or external model.

|Method|Shared .8 %|Independent %|Acquire µs|Total µs|
|---|---:|---:|---:|---:|
|Midpoint|97.974|97.899|16.7|74.5|
|Fitted posterior|99.455|97.480|61.7|120.5|
|Scalar MLP|99.317|97.703|69.1|133.6|
|Projected scalar|99.334|97.713|76.8|142.3|
|Boolean MLP|99.454|97.589|91.8|156.9|
|Extracted cutoff|99.454|97.589|97.6|161.5|
|Gold diagnostic|100|100|0.2|57.5|

**Primary paired contrasts** (97.5% intervals, pp). Boolean minus
scalar +0.137 [0.009, 0.297], UNCERTAIN at +0.25. Fitted minus
Boolean +0.0004 [−0.183, 0.155], PASS at −0.25. Both made 218
errors but exchanging Boolean for fitted fixed 46 and broke 46.
Exchanging scalar for Boolean fixed 99 and broke 44. On independent
tasks that exchange fixed 198 and broke 243. The shifted contrasts were
−0.114 [−0.379, 0.161] and −0.110 [−0.464, 0.251], respectively.
No claim of robustness or historical causation.

No predicted Boolean row violated monotonicity on correlated tasks.
Three of 6,912 rows did under shift. Extraction changed no evaluated
mask in either regime. Thus compressing the answers to cutoffs preserved
observed behavior but adds work at one graph per task. This is not
functional equivalence across all graphs. To reproduce flip counts,
XOR each method mask with gold in trial zero, then count set bits of
the first error mask absent from the second, and conversely.

## Costs, verification and next test

Median offline generation 15.14 ms for scalar and posterior together,
14.39 ms for Boolean replay of the same data. Prior fitting 0.96 ms,
scalar feature construction and fitting 689.84 ms, Boolean 1035.30 ms.
Scalar and Boolean weights plus biases use 1544 and 2088 bytes in
float64, excluding runtime. Five scalar and six Boolean fits reached
the 150 iteration cap with convergence warnings retained as a limitation.
No test-driven refitting. Peak memory and strong teacher comparison
unmeasured. Timing differences include scikit-learn dispatch overhead.
Next test prior mismatch detection using support alone on fresh tasks,
including intermediate correlations, against midpoint and fitted controls.

Runner 77f6cbef, Linux AMD EPYC 9V74 CPU 2 uncontrolled clock, CPython
3.12.14, NumPy 2.3.5, scikit-learn 1.8.0. Raw trials store acquisition
ns, total ns, rule or answer rows and output mask. Summary count rows
are repeated queries, nonmonotone rows, then errors in arm order.
Replay regenerates inputs, verifies identical outputs across trials,
checks posterior by latent enumeration and evaluates every triple
without the packed bank. Archived replay matched byte for byte.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
cp results/r884/{*.gz,meta.json} "$D"
python scripts/check_r884.py "$D" && cmp "$D/summary.json" results/r884/summary.json
N=$(mktemp -d)
taskset -c 2 python scripts/r884.py "$N"
python scripts/check_r884.py "$N"
```
