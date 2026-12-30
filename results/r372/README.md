# R372 · Deferring repeated partitions did not recover the feedback gain

[Registration and failed preflight](../../research/R372.md) · [Traces and banks](tasks.jsonl.gz)
· [Host](meta.json) · [Tests](summary.json) · [Partition counts](redundancy.json)
· [Post hoc coverage](scope.json)

Run `bash scripts/replay_r372.sh /tmp/new-r372` from a full checkout
with [R371 dependencies and timing boundaries](../r371/README.md).
Collection 3b8d51a. Linux Xeon 8573C pinned to CPU 0, 2300 MHz
snapshot, uncontrolled clock, one BLAS/OpenMP thread. GCC 14.2 -O3
AVX2/POPCNT retrieval, integer weights, double exponential before
rounding. Three fresh seeds 37201–3, 128 synthetic minimal binary
five-state graphs each. Same initial 36 replies, 1024 candidates,
12 additional questions and R367 weighted solver. H64 calibration
per 16 tasks, 1% flips through length six and 9% above, coupled by
reply position. Each 11-byte DFA executes 128 fresh length-70 words
with zero neural calls.

D freezes R361 votes like F. It defers any question constant on
positive-mass candidates or inducing a previously selected tail split
up to complement. After exhausting distinct splits it resumes F's
ranking. A recomputes votes after every answer.

|Policy|Exact by seed|Total /384|Word %|Repeated /4608|Supply s|Solver s|Total s|
|---|---|---:|---:|---:|---:|---:|---:|
|A adaptive|122,125,115|362|99.471|92|0.993|6.103|7.349|
|D diverse fixed|102,100,93|295|96.779|32|0.970|5.895|7.126|
|F fixed|103,100,92|295|96.816|485|0.925|5.384|6.559|

Totals include setup, calibration, supply, weighting, search and
execution. Exclude validation, reference generation, unused bank
decoding, compilation, transport and process startup. Solver peak
1736–1740 KiB excludes acquisition. No whole-path RAM or energy result.

All three local H06 targets FAIL. Paired central 98.4% intervals
from 10000 cohort draws within seeds give D−F exact 0.00 points
[−0.78,0.78] against +5, D−A word accuracy −2.69 points
[−3.26,−2.11] against −1 and D savings over A 3.04% [−3.49%,9.80%]
against 10%. The last upper bound is close to the threshold and
single-run timing does not capture between-run clock variation.

D changed question sets on 117 tasks, rescued one exact recovery
and lost one. Sparse discordance limits bootstrap resolution.
Post hoc, 375 targets matched a positive-mass bank table byte for
byte. A recovered 361 of these versus 295 for both fixed methods.
Only one of A's 67 net extra recoveries came from the remaining nine.
Missing targets alone cannot explain the gap. Distinct partitions
can still split almost the same candidates. Next test selecting
questions by the remaining mass of candidate pairs they separate,
with fixed total replies and the original adaptive comparator.

Independent packed-vote replay checked all tail choices. Verified
72 sampled global optima, 1152 language products and 147456 labels.
R371 summaries and redundancy counts reproduced byte for byte.
No global H1–H3 or teacher conclusion.
