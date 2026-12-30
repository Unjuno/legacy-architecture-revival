# R900–901 | How much prior estimation does collision inference need?

[Small prior protocol](../../research/R900.md) · [Fixed prior protocol](../../research/R901.md) · [Fixed prior data](../r901/) · [Risk derivation](../r898/README.md)

## R900 | Nested data

On this synthetic mixture, 128 training tasks sufficed for the fitted
posterior. The shared-copy model has one fitted parameter. Estimate
it from the proportion of equal cutoff pairs within each seven-type
training task, pooled across tasks. The two types either both copy the
common cutoff or agree with probability one sixth. Thus if agreement
is m, the nonnegative estimate is sqrt((6m−1)/5), used here with
agreement above chance and below one. This assumes a known family.
Linear heads receive the same examples and equivalent cutoff labels.

|Arm|Repeated accuracy %|Panel µs|
|---|---:|---:|
|Midpoint|97.609|162.12|
|Fitted 128|98.317|221.71|
|Fitted 1024|98.316|221.49|
|Signed 128 repaired|98.220|217.44|
|Categorical 128 repaired|98.067|216.99|
|Categorical 1024 raw|98.243|217.51|

Fitted 128 minus fitted 1024 **PASS** +0.00038 pp [−0.00138, 0.00289]
at −0.10 pp. Savings **PASS** −0.10% [−1.61, 1.38] at −5%.
This is a cost tolerance test, not evidence of online acceleration.
Summed median offline stages were 1.82 vs 13.75 ms (generation 1.514
vs 12.612, fit 0.100 vs 0.828, caches 0.209 vs 0.313 ms).
No projected online payback from further training is established.

**Conditional gap PASS** on the fixed matrix. Of 1,064,016 repeated
queries the known-rate minimum expected errors were 16,938.06 vs
20,341.88 for repaired categorical 128 and 17,703.31 for fitted 128.
The latter removed 77.52% of excess expected errors against a 50%
screen. These are conditional expectations on R900, not counts of
observed corrections. The remaining gap is concentrated at copy rates
0 and .2 (about 502 and 241 excess errors). Rates were disclosed only
to the diagnostic. It assumes independent graphs and noiseless probes.

## R901 | Remove fitting altogether

On fresh panels the prespecified constant .5 passed both local
criteria. Prefer it here if avoiding training matters. It still
requires the shared cutoff family, the probe grammar, table compilation
and online inference from each task's observations. There is no
evidence here that arbitrary domains can dispense with learning.

|Prior|Repeated accuracy %|Panel µs|Cutoffs changed vs fit128|Answers changed|
|---|---:|---:|---:|---:|
|Midpoint|97.542|214.26| | |
|Fitted 128|98.298|276.34|0|0|
|Fitted 1024|98.297|276.14|24|28|
|Fixed .5|98.312|276.15|1768|854|
|Training-family .8 diagnostic|98.297|276.99|26|22|

Fixed .5 minus fitted 128 accuracy **PASS** +0.0146 pp
[0.0014, 0.0293]. Savings **PASS** +0.067% [−0.376, 0.555].
This small accuracy difference is below the magnitude of the tolerance.
Fixed .5 compilation took 0.231 ms median vs about 2.58 ms for
fitted 128 including data creation and compilation. Compare times
within each run. Across 184,320 cutoffs and 2,688,000 answers,
changing training sample size rarely changes the discrete decision.
Changing the assumed parameter more substantially still affects only
some downstream answers. Next challenge the fixed prior by changing
the family itself, for example with unequal groups and skewed latent
frequencies. A misspecified family could reverse this recommendation.

## Reproduce

Runners 0a274f1b and 9f692255. Linux AMD EPYC 9V74 CPU 2, uncontrolled
clock, single BLAS thread, CPython 3.12.14, NumPy 2.3.5, sklearn 1.8.0,
float64 and integer masks. Each study uses 24 independent blocks, 960
panels, 16 graphs per panel and 175 triples. Times are means of five-trial
medians including encoding, bank construction, inference and masks on
resident inputs. Accuracy weights rates and blocks equally. Intervals
are paired 97.5% whole-block bootstrap intervals. Offline timing arrays
for fitted arms contain generation, estimation, grammar and panel
compilation ns followed by the estimate. Fixed arms record compilation
ns and constant. Linear arms record generation, fit, projection and
repair or assignment ns. Summary counts are repeated queries then
errors in arm order. Checkers enumerate posterior masses and pairwise
answers, R900 also refits linear heads and checks risk counts.
No teacher, energy or memory verdict.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for i in 900 901; do
  D=$(mktemp -d)
  cp results/r$i/{*.gz,meta.json} "$D"
  python scripts/check_r$i.py "$D"
  cmp "$D/summary.json" results/r$i/summary.json
  N=$(mktemp -d)
  taskset -c 2 python scripts/r$i.py "$N"
  python scripts/check_r$i.py "$N"
done
```
