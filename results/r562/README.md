# R562–563 · Ambiguity and reuse of comparison trees

See [R561 task](../r560/README.md), [tie protocol](../../research/R562.md)
and [library protocol](../../research/R563.md). Each fresh sample
has 512 six-field tasks. Intervals use paired task t estimates at
95%, conditional on the library. All 90 orders per task are exact.

## R562

At each reachable subset of orders, group allowed pairs by the
R561 vector. Equal scores force the first pair in each group.
Restricted DP minimizes total path length over those representatives
and repeats this restriction in both children. Every shared
deterministic vector scorer with the same ties is constrained by
this bound. The relaxed DP can choose different scores in each
state, so it need not be attainable by one shared regressor.

|Tasks|Any unequal costs among tied moves|Strictly higher optimum|Mean added questions|
|---|---:|---:|---:|
|R561 replay|265|1|0.000109|
|Fresh|249|2|0.000217|

**FAIL** at 0.02. Fresh interval [−0.000084, 0.000518].
Only two positive observations make the t approximation fragile.
Negative endpoints are sampling artifacts. On replay the forced
gap is tiny beside R561's learned excess over unrestricted DP
(about 0.056). The difference still includes cross-state restrictions,
estimation and off-policy error. It cannot all be assigned to training.
A witness records the order mask in R560 order, then two pairs
of query ID and summed optimal child cost excluding the common
current step. Independent set DP checked every task and witness.
All archived R561 policies respected the restriction.

## R563

[Raw summary](../r563/report.json). For each ordered list of 90
winners, number distinct winners by first occurrence. Two tasks with
the same resulting bytes partition the same orders into identical
winner classes. Relabeling leaf slots therefore preserves the full
decision function and every path length. This is template retrieval.
It still requires enumerating all orders before lookup.

|Builder|Mean questions|Mean build ms|Mean execution μs per 90|
|---|---:|---:|---:|
|Entropy|1.54970|1.036|27.31|
|Cached entropy|1.54970|0.801|24.25|
|Cached optimum with entropy fallback|1.53974|0.803|25.67|
|Fresh exact DP|1.51591|9.662|28.75|

**FAIL** at 0.02 despite positive savings of 0.00996
[0.00563, 0.01429]. Exact templates improved 26 tasks and tied
486. Cached entropy preserved every entropy tree. Of 326 hits,
90 needed no query. On hits the optimal library averaged 1.077
vs 1.092 entropy. On 186 unseen partitions both caches reverted
to entropy at 2.351 vs exact 2.286. The library does not solve
generalization to unseen partitions.

R560's 512 groups gave 244 templates per library. Entropy required
0.571 s and 51,241 JSON bytes, exact 3.259 s and 51,024 bytes.
At matched correctness and 90 executions per new task, divide
offline seconds by mean seconds saved on build plus execution
versus uncached entropy. Estimated payback is about 2,400 tasks
for cached entropy and 13,900 for cached optimum at this mix.
These are descriptive projections from a single session with
resident data, no extra answer latency and stable hit rates.
The optimal library costs more than cached entropy both offline
and per task at these means. Clock noise matters for small gaps.
No charge for prior group acquisition, serialization, audit or
maintenance. No peak memory, energy or teacher comparison.

## Reproduce

As R561, Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0 and sklearn
1.8.0. Pinned batch-one CPU runs with shared subset caches.
See meta.json and runs.jsonl per experiment. Timing arrays are
minimum, median, maximum and mean ns. R563 checks both serialized
libraries, all 2,048 emitted trees and optimality via independent
set DP. Use fresh output directories. R563 reads archived R560
and regenerates prior groups for exclusion.

```sh
export OPENBLAS_NUM_THREADS=1
python scripts/r562.py /tmp/new562
python scripts/check_r562.py /tmp/new562
python scripts/r563.py /tmp/new563
python scripts/check_r563.py /tmp/new563
```

Next compare canonical chain permutations against direct lookup
at fixed library input and held-out groups. Measure added hits on
nontrivial orders and charge canonicalization in both phases.
