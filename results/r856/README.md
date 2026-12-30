# R856–857 | Hidden groups and the value of order-three statistics

[R856 design](../../research/R856.md) · [Summary](summary.json) ·
[R857 design](../../research/R857.md) · [Fresh summary](../r857/summary.json)

When several cutoffs coexist, a fitted finite mixture transferred better
than the pooled direct decoder in this synthetic family. The number of
centers need not be supplied if training labels are plentiful and the
candidate families are correct. This concerns a population parameter,
not membership recovery or language understanding.

## R856 | No group labels

For each task choose distinct centers uniformly among six cutoffs.
Independently per type, copy a random center with probability 0.8 or
draw uniformly. Labels for training are cutoffs, never center identities.
Use 1,024 seven-type training tasks per seed, then three signed probes
per type at test on 12 types. Two-center tests use 1,280 fresh graphs.
Another 640 use three centers without retraining. The same R852 byte
lanes execute all rules. Score repeated-type triples among 175 requests.

|Estimator|Two-center hit %|Three-center hit %|Two-center cutoff %|Median acquisition µs|
|---|---:|---:|---:|---:|
|Local median|97.589|97.684|66.29|18.04|
|R855 average|98.557|98.039|80.94|77.87|
|Direct pooled MLP|98.225|98.007|75.97|119.59|
|Projected MLP|98.225|98.007|75.99|125.34|
|Fitted two-center|98.837|98.249|84.23|76.19|
|Empirical mixture|98.836|98.123|84.28|109.57|
|Informed prior|98.843|98.202|84.25|76.17|

Direct missed both +0.5 pp gates (**FAIL**). Against R855 the gain
was −0.332 pp [−0.468,−0.225], against fitted two-center −0.612 pp
[−0.796,−0.439]. Paired 97.5% intervals use five seed blocks, so
uncertainty is exploratory. Direct fixed 212 errors and introduced 506
vs R855. Projection fixed three inconsistent slots without changing
hit accuracy. The empirical control integrates all training histograms
with a half count per cutoff, avoiding a center count assumption.
The two-center arm knows family form. The diagnostic knows the true
prior and still lacks realized cutoffs. On shift its conditional expected
hit rate was 98.340% vs 98.288% fitted, despite reversed sample ranks.

Median setup across seeds was 19.23 ms common data, 1.15 ms moment
fitting including two-center prior construction, 2.38 ms histogram
creation or 586.07 ms neural features and fitting. Fitted binding and
execution medians were 33.12 and 34.36 µs vs direct 34.65 and 35.20 µs.
One shuffled observation per task. No retrieval or training charges
in session numbers. No neural payback observed.

## R857 | Match pair agreement deliberately

For m centers and copy probability p, pair agreement equals
1/6 + p²(1/m − 1/6). Conditional on the center set, each cutoff has
mass (1−p)/6 plus p/m if selected. Summing cubed masses gives the
probability that three independent types agree. Choose p separately
to hold pair agreement at 28%. Fit p for each candidate from observed
pairs and select the closest predicted triple rate. Only training
labels enter this choice. Posterior medians then use the three probes.

|True centers|Mean observed pair %|Triple %|Correct panels|Hit %|Difference vs informed pp [95%]|
|---|---:|---:|---:|---:|---|
|1|27.995|11.257|64/64|97.755|−0.010 [−0.025,0.000]|
|2|27.989|9.538|64/64|98.090|+0.015 [−0.024,+0.059]|
|3|27.934|8.381|64/64|98.180|+0.008 [0.000,+0.025]|

Both gates **PASS** per family. Wilson intervals on selection are
94.34–100% each. The pair-only control always chose one by tie rule,
since the observed rates fit all three candidates. This does not
exclude other information in training labels. A panel has 1,024
training tasks and 16 test tasks. This scale, balanced centers and a
closed catalog favor selection. No speed verdict. Next vary center
weights to test whether different mixtures can share both moments.

## Reproduction and data

Runners a1522d0d and 3b669eaf. Linux AMD EPYC 9V74, uncontrolled clock,
CPU 2, CPython 3.12.14, sklearn 1.8.0, NumPy 2.3.5, float64 probabilities
and integer masks. One graph per call, no generator at execution.
No energy, RAM or teacher comparison. R855 replay matched. R856 fresh
training reproduced all predictions. Independent checkers regenerate
tasks, verify mixture decisions via separate likelihood products,
and compare masks with direct adjacency logic. R857 also recounts
training pairs and triples from labels.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for n in 856 857; do
  D=$(mktemp -d)
  taskset -c 2 python scripts/r$n.py "$D"
  python scripts/check_r$n.py "$D"
done
~~~

For audit only copy runs.jsonl.gz and meta.json into an empty directory
and run its checker with assertions enabled. R856 rows contain graph,
labels, observations, requests and per-arm cutoffs, hit mask and ns
(acquire, bind, execute). Summary counts follow R854 (fixes and
regressions vs average). R857 panel stats contain pair and triple rates
and selected counts, tasks store cutoffs, mask, acquisition ns and
combined binding plus execution ns. Timing ranges are min/median/max.
