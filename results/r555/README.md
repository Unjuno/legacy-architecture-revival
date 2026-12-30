# R555–557 · Can learned priorities reduce the cost of an exact decision?

Synthetic extension of R554. Each task exposes eight chains of three signed
fields and 64 distinct bit strings. Recover the lexicographic winner by
asking about field pairs across chains. A hidden uniform interleaving
answers truthfully. No model calls inside deployed policies. This is an
interactive information budget, with access to simulated answers.

## R555

All 3 × 1024 correct. Mean comparisons and median local microseconds
were 21.635 and 324 for cached skip, 19.559 and 589 for first conflict,
20.441 and 790 for focused. **FAIL** for focused at 10% savings,
paired margin −0.970 calls [−1.324, −0.617]. Immediate coverage
can be wasted when the provisional winner changes. First was secondary.

The provisional order respects reachability. A rival beating the
winner on field i while matching every predecessor can place i
immediately after those predecessors in a linear extension. Conversely,
any actual reversal has a first such difference. Thus absence of
conflicts certifies the winner. A conflict admits an earlier winning
difference in the provisional order, necessarily incomparable with i.
Asking that pair strictly shrinks the unknown relation.

## R556

The only learned component predicts normalized rank from normalized
counts of predecessors and successors. Each training row aggregates
field positions at R555 first decision states. Positive counts weight
squared error. Projecting scores and sorting yields a fixed ordinal
table. This generates an ordering component of a fixed solver.
It does not generate the proof procedure or the hidden order.

All 6 × 1024 correct. Mean comparisons for first, balance, ratio and
three learned fits were 19.546, 20.200, 19.630, 19.808, 19.780,
19.780. **FAIL** at 10% savings, margin −2.198 [−2.391, −2.005].
All fits required more comparisons on average than first. Rank loss
ignores which fields discriminate rivals. This experiment does not
isolate loss design from information lost by the two counts.
Extraction took 912 ms plus 21–26 ms per fit and under 1 ms to compile.
Initial import and sklearn positional argument failures occurred
before evaluation and were fixed in 328a5d2d and db140046.

## R557

All 7 × 1024 correct. Compiled first matched every original question.
At 10,000 uses with existing training logs, expected microseconds
per decision (mean measured policy plus amortized build) were
497.5 cached skip, 737.3 compiled first, 806.0 original first,
765.8 ratio and 842.1 averaged across fits. **FAIL** at 5% time
savings vs compiled first, margin −141.6 μs [−172.1, −111.0].
Without builds the learned average is about 748 μs and uses more
calls (19.724 vs 19.307). No estimated payback against compiled
first even with unlimited reuse at these point estimates.

A uniform extra serial wait per comparison shifts the choice.
Dividing the 239.84 μs overhead by 2.383 saved comparisons gives
about 101 μs per reply at the crossover. With 1 ms assumed wait,
compiled first takes 20.044 ms vs cached skip 22.187 ms. This
sensitivity calculation assumes fixed policies and additive latency.
It excludes training transcript acquisition, independent research
audits, model loading, human labor and maintenance. Recheck with
actual service latency and clustered cases before deployment.
Next target the repeated 64-candidate mask construction and measure
end-to-end savings without changing the certificate.

## Replay

Use repository root and fresh output names. R556 reads archived
R555 logs and R557 reads archived R556 training.json. See
[protocols](../../research/R555.md), [R556](../../research/R556.md)
and [R557](../../research/R557.md). Python 3.12.14, NumPy 2.3.5,
SciPy 1.17.0 and scikit-learn 1.8.0. Batch one, Python integer
masks and float64 learning. One randomized pass per task, pinned
CPU, dynamic clocks unregulated. Each meta.json records revision
and hardware snapshot. Policy wall time starts with in-memory
chains, signs and bit strings and ends with the winner index,
including local answers and logging. Report ranges give min,
median, p95 and max calls and min, median and max ns. Query codes
store twice the row-major index in a 24 by 24 matrix plus a
Boolean for row preceding column. The audit independently checks
truth, closure and stopping certificates alongside policy replay.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python scripts/r555.py /tmp/new555
python scripts/check_r555.py /tmp/new555
python scripts/r556.py /tmp/new556
python scripts/check_r556.py /tmp/new556
python scripts/r557.py /tmp/new557
python scripts/r557.py /tmp/new557 check
```

Intervals are conditional on the fits and session. These results
address question selection and H09 construction costs locally.
They do not establish a historical cause, teacher parity (H2)
or superiority to lightweight neural inference (H3).
