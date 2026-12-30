# R904–905 | How much does knowing the copy rate buy?

[Matched design](../../research/R904.md) · [Boundary protocol](../../research/R905.md) · [Boundary records](../r905/) · [Family controls](../r902/README.md)

## R904 | Unknown dependence

All arms share the same known population of six single and fifteen
paired centers, with half the mass on each family and equal weights
within a family. For each type the cutoff is copied from a uniformly
chosen member of its task's center set with probability p. Otherwise
it is uniform from 1 to 6. Neither statement implies the structure
itself can be inferred for free.

* Fixed uses p = .5. Oracle receives the test rate only for diagnosis.
* Fit maximizes the summed log likelihood of 128 earlier width-seven
  supports over 0 through .95 in steps of .05. Only three signed
  probes per type are supplied. No gold cutoffs or center labels enter
  estimation. Historical and evaluation tasks share a rate.
* Uniform integrates over p in [0,1] separately for each new task.
  Given the center set, each type's probability of matching the
  probes is affine in p. A joint probability for 12 types is a product
  of 12 such factors. Adding a hit constraint narrows one factor
  without increasing the degree. Seven-point Gauss–Legendre quadrature
  integrates both degree-at-most-12 polynomials exactly in real arithmetic.
  Normalize after integration. This is a chosen prior, not knowledge
  of the four test rates.

|True p|Mean fit|Fixed %|Fit %|Uniform %|Oracle %|
|---|---:|---:|---:|---:|---:|
|.10|.094|97.424|97.495|97.484|97.539|
|.35|.340|97.935|97.945|97.947|97.946|
|.65|.650|98.665|98.653|98.631|98.656|
|.90|.898|99.283|99.360|99.339|99.362|
|Equal mix| |98.327|98.363|98.350|98.375|
|Panel µs| |255.36|257.43|482.05|257.25|

Repeated accuracy vs oracle, paired 98⅓% intervals. All three
**PASS** at −0.10 pp. Fixed −0.049 [−0.081, −0.016], fit −0.012
[−0.036, 0.013], uniform −0.025 [−0.045, −0.007]. This average
does not guarantee the same margin per rate. Uniform expands the
dictionary to 147 components with no observed advantage over fit
on this mixture. Grammar setup took 0.126 ms, fixed 0.890 ms,
uniform 4.290 ms and grid preparation 2.984 ms once. Median historical
generation, estimation and compilation were 2.325, 1.174 and 0.164 ms.

## R905 | Near independence, fresh blocks

|True p|Mean fit|Fixed %|Fit %|Midpoint %|Oracle %|
|---|---:|---:|---:|---:|---:|
|0|.050|97.364|97.509|97.512|97.512|
|.03|.050|97.398|97.492|97.442|97.559|
|.07|.065|97.415|97.589|97.602|97.564|
|.10|.085|97.600|97.660|97.598|97.654|
|Equal mix| |97.444|97.563|97.539|97.572|
|Panel µs| |269.82|275.40|168.20|270.11|

Paired 97.5% intervals. Fixed **UNCERTAIN** −0.128 pp [−0.180,
−0.078]. Fit **PASS** −0.009 pp [−0.053, 0.039]. The point estimate
for fixed misses the margin but the interval straddles it. A pass
for fit and uncertainty for fixed do not test their direct difference.
Rates .03 and .07 were off grid. Estimates near zero were noisy and
biased upward. Good decisions need not identify the exact parameter.
The descriptive midpoint control is the lower median of feasible
cutoffs. It matched the oracle exactly at zero as expected. R905
grammar, fixed and grid preparation took 0.169, 0.953 and 4.088 ms.
Historical generation, estimation and compilation medians were
2.543, 1.174 and 0.171 ms. Compare timings only within runs.

For the broad R904 mixture, fixed is the cheapest tested practical
setup meeting the margin. If weak dependence is plausible and
representative history exists, fit is the only method with confirmed
quality in both experiments. Next compare midpoint directly with
fit under a change between history and deployment. The known family
weights, noiseless probes and stable historical distribution restrict
generalization. No strong teacher, energy, peak RAM or real data test.

## Reproduction

Runners 08300e77 and 64ebc918. Linux AMD EPYC 9V74 CPU 2, uncontrolled
clock, single BLAS thread, CPython 3.12.14, NumPy 2.3.5, float64 and
integer output masks. Each study has 24 independent seed blocks,
four rates and eight panels per rate. Each panel has 16 fresh graphs
sharing 175 triples. Timings are means of five-trial medians including
support encoding, bank construction, inference and answers on resident
inputs. Accuracy averages seeds and rates on repeated triples. Intervals
use 10k whole-block resamples. Raw times are ns. Training metadata
records seed, rate, estimate, grid log likelihoods and stage durations.
Counts start with repeated queries then errors by arm. Replay rebuilds
support likelihoods, checks marginal cutoffs via leave-one-out products
and nine-node quadrature, then verifies pairwise answers. Both archived
summaries matched byte for byte.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for i in 904 905; do
  D=$(mktemp -d)
  cp results/r$i/{*.gz,meta.json} "$D"
  python scripts/check_r$i.py "$D"
  cmp "$D/summary.json" results/r$i/summary.json
  N=$(mktemp -d)
  taskset -c 2 python scripts/r$i.py "$N"
  python scripts/check_r$i.py "$N"
done
```
