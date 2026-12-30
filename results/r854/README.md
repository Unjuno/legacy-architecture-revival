# R854–855 | Shared evidence helps, but does it need a neural generator?

[Design](../../research/R854.md) · [Summary](summary.json) ·
[Hidden-regime design](../../research/R855.md) · [Fresh summary](../r855/summary.json)

For correlated synthetic cutoffs, fit the shared prior and send twelve
posterior medians to the existing R852 lane executor. If dependence
is uncertain, averaging the two candidate priors met the registered
accuracy tolerance in both regimes. No model calls during execution.
Neither result establishes language understanding or a teacher speedup.

## R854 | Same observations, different estimators

Each task draws one uniform cutoff in 1..6. Each type copies it with
probability 0.8 or independently redraws. The marginal remains uniform.
Training uses 1024 tasks of seven types per seed. Test uses 128 new
twelve-type tasks per seed and regime. Only three signed degree probes
per type are observed. Score repeated triples because other queries
are independent of the learned thresholds. Five paired seed clusters.

|Construction|Shared hit %|Independent shift %|Shared slot %|Mean acquisition µs|
|---|---:|---:|---:|---:|
|Local lower median|97.717|97.721|66.33|22.54|
|Fitted shared posterior|99.508|97.300|93.44|73.77|
|Direct pooled MLP|99.346|97.521|91.73|117.20|
|Projected MLP|99.373|97.521|91.93|138.96|
|Unrelated pooled context|97.674|97.629|66.18|109.69|

Direct vs local **UNCERTAIN** at the +1 pp gate, +1.629 pp
[0.933,2.416]. Direct vs fitted **FAIL**, −0.162 pp [−0.253,−0.068].
Intervals are paired 97.5% seed bootstraps. Direct fixed 852 local
errors but introduced 130 across 44,322 shared-regime repeated queries.
Projecting 15 inconsistent slots removed 12 downstream errors.
The shuffled control keeps local probes and replaces only the pooled
mean with another task's mean. Evidence sharing explains much of the
gain. The classical model has the advantage of knowing the family form.

Pair agreement equals one sixth plus five sixths of squared copy
probability. Invert empirical agreement on training labels to fit the
probability without latent labels. For each possible latent cutoff,
multiply observation likelihoods over types, then marginalize before
taking each median. The checker independently sums latent contributions.
Median shared data preparation 13.82 ms, fit 0.877 ms vs 876.43 ms
for neural features and training. One neural fit reached 150 iterations.
Mean acquisition plus binding plus one 175-request SQLite session was
139.54 µs fitted and 187.38 µs direct, excluding training, probes,
shared grammar (2.75 ms) and source preparation (19.86 ms).
No demonstrated neural payback. No energy or memory comparison.

## R855 | Hide the regime

Fresh ten-seed study. Give equal prior probability to independence and
fitted sharing, then weight them by the likelihood of the probes.
The informed diagnostic knows the true regime but not the true cutoffs.
Compare posterior medians after averaging, not averages of decisions.

|Regime|Local %|Always shared %|Hard selection %|Average %|Informed %|
|---|---:|---:|---:|---:|---:|
|Shared|97.511|99.465|99.419|99.448|99.465|
|Independent|97.618|97.639|97.632|97.694|97.618|

Average minus informed was −0.017 pp [−0.034,−0.003] and +0.077 pp
[−0.158,+0.336]. Both **PASS** the −0.25 pp floor. The small positive
sample difference does not establish superiority to the informed rule.
Always sharing lost to local under shift in R854 but not here. Avoid
claims of consistent shift harm. Hard selection chose shared in 1245/1280
shared tasks and 29/1280 independent tasks. Averaging cost median
71.16 and 70.86 µs respectively for acquisition only. R855 checks
answers from complete graphs without timing SQL. The next falsification
test should use multiple latent clusters outside this two-prior family.

## Reproduce

Runners 17ec26d7 and d7a8915c. Linux AMD EPYC 9V74, CPU 2, uncontrolled
clock, CPython 3.12.14, NumPy 2.3.5, sklearn 1.8.0, SQLite 3.53.1,
float64 learning and integer masks. One task per batch. R852 and R853
summaries replayed. Fresh R854 training reproduced all rules and answers.
Both compressed archives replayed exactly. Assertions required.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for n in 854 855; do
  D=$(mktemp -d)
  taskset -c 2 python scripts/r$n.py "$D"
  python scripts/check_r$n.py "$D"
done
~~~

For audit only copy each runs.jsonl.gz and meta.json to a fresh directory.
R854 count columns are repeated queries, errors, correct slots,
inconsistent slots, fixes and regressions vs local. Time columns are
acquisition, binding and median of three executions, in ns. R855 count
columns are repeated queries, shared selections and errors by table
order. Timing ranges are minimum, median and maximum. Raw records
include targets, observations, graphs, queries, decisions and masks.
