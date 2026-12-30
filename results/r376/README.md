# R376 · Midpoint acquisition passed both margins under injected 3 ms delay

[Registration](../../research/R376.md) · [Traces, banks and trials](tasks.jsonl.gz)
· [Host](meta.json) · [Decisions and seed results](summary.json)

Run `bash scripts/replay_r376.sh /tmp/new-r376` from a full checkout
with [R375 prerequisites](../r375/README.md). Collection a274a88.
Linux Xeon Platinum 8573C CPU 0, 2300 MHz snapshot, uncontrolled
frequency, single BLAS/OpenMP thread. GCC 14.2 -O3, AVX2/POPCNT
retrieval, integer scores and double exponential before rounding.

## Fixed comparison

Seeds 37601–3 × 128 new synthetic minimal binary five-state graphs.
Exclude previous graph structures through R374. R375 reused R374.
H64 calibration per 16 tasks, 1% flips through length six and 9%
above, coupled by reply position. Local synchronous simulator sleeps
3 ms per request, then answers its words sequentially. Both acquire
36 initial answers in one request and retrieve 1024 candidates.
A updates likelihood votes before each of 12 single requests. M
uses R374 pair coverage twice, updating after six answers. R367
constructs an 11-byte DFA from all 48 answers. It evaluates 128
new uniform length-70 words without a generator.

|Policy|Exact by seed|Equivalent /384|Word %|Rounds|Total s|After subtracting waits s|
|---|---|---:|---:|---:|---:|---:|
|A adaptive|119,120,118|357|99.308|13|23.260|7.642|
|M midpoint|114,117,117|348|98.942|3|11.133|7.540|

Totals sum task medians of three randomized paired repetitions,
charging catalogue setup once and calibration once per cohort.
Include query selection, answer simulation, waiting, retrieval,
construction and execution. Exclude compilation, imports, archive I/O,
evaluation input generation, validation and reference labels.
Residuals subtract measured waits before taking medians and do not
represent a separate zero-delay run. Median sleeps were 3.091 and
3.094 ms respectively. Maximum A sleep was 60.773 ms. No trimming.

## Registered decisions

Both margins PASS using 10000 paired cohort bootstrap draws within
seeds and central 97.5% intervals. M−A word accuracy −0.366 points
[−0.842,+0.094] clears −1. A/M elapsed ratio 2.089 [2.030,2.152]
clears 2. Intervals condition on one host and one synthetic channel.
M gained five exact recoveries, lost fourteen and left 365 unchanged.
The 2.34-point net exact loss matters when full language equivalence
is required. No exact noninferiority decision was registered.

The residual ratio was only 1.014. Most savings come from ten fewer
waits during acquisition. Both deploy the same scalar executor.
This result establishes neither faster inference nor parity with
a learned teacher. No real network, isolated peak RAM, energy or
general H1–H3 decision. Use M only where acquisition rounds dominate
and the word criterion is appropriate. Next compare a learned
batched question policy under these same round and reply budgets.

Verified minimality by pairwise distinguishing suffix search, dense
vote replay, calibrated weights, positional flips, all 2304 timing
records, 48 sampled global optima, 768 language products and 98304
word labels. Repeats must match traces, costs, tables and outputs
before their timing records are saved. Retested the R375 archive.
