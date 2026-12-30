# R852–853 | Learned rules and execution cost are separable

[Protocol](../../research/R852.md) · [Results](summary.json) ·
[Conditional audit](../../research/R853.md) · [Census](census.json)

For this uniform prior, use the lower median of each feasible interval
and compile to byte lanes for repeated 175-query sessions. Learning
matched the median's expected decision quality but cost more to acquire.
Rules here are twelve integer thresholds, not an induced inference engine.

## R852 | Two independent decisions

* **Execution PASS.** Holding learned rules fixed, lanes reduced mean
  task-median session time from 45.88 to 37.30 µs, saving 18.71%
  [14.45,23.31]. All 112,000 answers per arm agreed across backends
  and with independent adjacency evaluation. One SQLite fetch, visible
  conversion and output are included. Rule binding is offline.
* **Acquisition FAIL.** Direct minus median on 44,346 repeated-type
  queries was +0.025 percentage points [−0.264,+0.273], missing +1 pp.
  Direct fixed 307 errors and introduced 296. The other 43,743 were
  unchanged in correctness. Distinct-type queries never use a threshold.

|Construction|Correct slots %|All 12 exact %|Repeated hit accuracy %|All accuracy %|Mean acquisition µs|Lane binding µs|Lane session µs|
|---|---:|---:|---:|---:|---:|---:|---:|
|Fixed two|16.76|0|84.96|94.05|0.75|59.25|36.57|
|Lower median|66.17|0.31|97.68|99.08|23.35|53.98|35.57|
|Direct MLP|66.37|0.94|97.70|99.09|151.12|58.77|37.30|
|Feasibility projection|66.37|0.94|97.70|99.09|176.08|57.17|36.60|
|Gold injection|100|100|100|100|0.57|61.85|37.30|

Projection changed no rule. Timing variation between identical rules
is measurement noise. Direct construction, binding and one lane session
sum to 247.19 µs versus 112.90 µs for median, before meta-training.
No demonstrated learning payback. A shared grammar took 0.566 ms,
additional lane compilation 0.838 ms and populating 640 BLOBs 13.413 ms.
Median training across seeds took 430.40 ms plus 18.10 ms data creation
(separate medians). Charge these once per trained model, then amortize
over served tasks. External probe collection, energy, peak RAM and
semantic teacher quality were not measured.

## R853 | Why exact recovery can be low

Three distinct degree probes from 1..5 give signed labels for a repeated
type in a star. They are computed directly from the degree predicate.
Under independent uniform cutoffs 1..6 and independent probes, all
consistent integers remain equally likely. If any cross edge fires,
the answer is fixed. Otherwise a degree d gives a positive answer when
the cutoff is at most d. The lower median predicts positive exactly
when at least half the feasible cutoffs do. This minimizes expected
Boolean error, allowing ties. Exact reconstruction is a different loss.

**PASS** on 40 signed observations × 12 degrees × six actions. The
initial cardinality check incorrectly expected 20 degree triples. It
stopped before risk evaluation and was corrected to 10, as logged.
The theoretical optimum conditional on the sampled test graphs, queries
and probes was 97.6503% on repeated queries. Median, direct and projected
rules all attained that expectation. Realized accuracy uses sampled
true cutoffs, hence differs. This result depends on the prior. Next
test a hidden shared task prior where other types inform each cutoff.

## Reproduce

R851 summary replay matched. Runner d66eb51f, Linux AMD EPYC 9V74,
clock uncontrolled, CPU 2, CPython 3.12.14, sklearn 1.8.0, NumPy 2.3.5,
SQLite 3.53.1, float64 learning and integer execution. Five independent
models, each trained on 1024 seven-type tasks, 128 fresh twelve-type
tasks per seed. Task sizes disjoint, local probe patterns intentionally
shared. Sessions use three shuffled repetitions. Intervals resample
five seed clusters, so precision is exploratory. No generator calls
during execution. Early import and estimator parameter failures before
training are preserved in startup/. Fresh training reproduced every
rule and answer, and the census matched byte for byte.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
taskset -c 2 python scripts/r852.py "$D"
python scripts/check_r852.py "$D"
python scripts/check_r853.py "$D"
~~~

For audit only copy runs.jsonl into the empty directory and run both
checkers. Raw records include graph, missing positions, probes, targets,
queries, inferred rules, masks and ns. Summary timing columns are
acquisition, fused and lane binding, fused and lane task medians.
Range rows are min/median/max. Census cells store signed probes,
feasible cutoffs, degree, six error counts and median excess.
