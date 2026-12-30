# R885–886 | Sparse evidence of prior mismatch

[Routing protocol](../../research/R885.md) · [Compilation protocol](../../research/R886.md) · [Compiled data](../r886/) · [R884 task](../r884/README.md)

**Compile the probe alphabet for a reused prior.** On fresh R886 tasks
the original likelihood selector took 114.97 µs vs 63.61 µs compiled
with identical decisions, rules and answers. Applying compilation to
always-fitted inference reduced the remaining advantage of switching
to 5.26%. Prefer always fitted for mixture accuracy among practical
arms, or switching if the smaller measured saving is worthwhile.
Neither study met both local gates.

Each of 32 blocks trains a shared-copy estimate on 1,024 width-seven
tasks at copy probability .8. Test 32 independent width-twelve tasks
per rate per block. Each type has three observed signed probes. The
likelihood rule chooses fitted inference over the interval midpoint
when the probes are more likely under fitted dependence than under
independence. The true rate is withheld except in the diagnostic.
The alternate vote uses fitted if six or more midpoints coincide.

|R885 copy probability|Fitted selected /1024|Midpoint %|Always fitted %|Likelihood %|True rate %|
|---|---:|---:|---:|---:|---:|
|0|33|97.688|97.445|97.665|97.688|
|.2|93|97.434|97.515|97.540|97.623|
|.4|345|97.761|98.372|98.086|98.423|
|.6|754|97.555|98.802|98.530|98.802|
|.8|993|97.756|99.511|99.472|99.511|

Switching recovers most of the independence loss but often defaults
to midpoint at intermediate rates. The mixture margin does not hold
pointwise. Accuracy is mean repeated-type triple accuracy over blocks
and rates. Time is mean task median including acquisition, compilation
of 175 output positions and evaluation on a resident graph.

|Pilot and arm|Accuracy %|Acquisition µs|Total µs|
|---|---:|---:|---:|
|R885 midpoint|97.639|14.22|71.28|
|R885 fitted|98.329|60.41|121.64|
|R885 likelihood|98.258|58.09|118.80|
|R885 vote|98.069|40.12|100.08|
|R886 midpoint|97.590|14.24|70.48|
|R886 compiled fitted|98.280|10.96|67.14|
|R886 compiled likelihood|98.235|7.85|63.61|
|R886 original likelihood|98.235|56.00|114.97|

Paired 97.5% intervals from 10k whole-block resamples. Likelihood
minus true-rate accuracy **PASS** at −0.25 pp in R885 (−0.151
[−0.231, −0.072]) and R886 (−0.150 [−0.216, −0.080]). Savings vs
matched fitted **FAIL** at 10% in both (2.34% [1.02, 3.69] and
5.26% [4.40, 6.20]). Comparisons are within study. No strong teacher,
power or peak memory test. This synthetic prior shift leaves the
observation grammar intact.

R886 enumerates ten probe subsets with four monotone patterns each.
For each possible shared cutoff, cache the probability of a compatible
cutoff given that shared value. Multiply across types and average over
six shared values. Under independence the corresponding row probability
is the feasible count divided by six. Probe sampling factors cancel.
The fitted posterior reuses the six products. Positive noise is required.
Median offline R886 generation 12.17 ms, fit 0.808 ms, cache 108.49 µs
per block. At observed mean savings vs the original selector this extra
setup takes about three tasks to repay, conditional on a stable prior.
Output compilation and execution together still consume about 56 µs.
Next test the compiled path against an equally optimized neural answer
head on changing graphs, charging setup over explicit reuse counts.

## Verification

Linux AMD EPYC 9V74 CPU 2 uncontrolled clock, single session,
CPython 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0, Python double and
integer masks. Three shuffled trials per task. Runners 78a4c8f1 and
a6b53cd6. Initial R886 self-import failed before data generation.
Each trial stores acquisition ns, total ns, rules, answer mask and
selection. Counts list repeated queries, two selector counts, then
errors in arm order. The verifier enumerates feasible values, reconstructs
posterior masses and checks pairwise answers without the output bank.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for i in 885 886; do
  D=$(mktemp -d)
  cp results/r$i/{*.gz,meta.json} "$D"
  python scripts/check_r$i.py "$D"
  cmp "$D/summary.json" results/r$i/summary.json
  N=$(mktemp -d)
  taskset -c 2 python scripts/r$i.py "$N"
  python scripts/check_r$i.py "$N"
done
```
