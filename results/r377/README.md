# R377 · Frozen neural questions save reuse time but lose accuracy

[Registration](../../research/R377.md) · [Traces, banks, timings](tasks.jsonl.gz)
· [Host](meta.json) · [Paired decisions](summary.json) · [Post hoc distances](distance.json)

Run `bash scripts/replay_r377.sh /tmp/new-r377` from a full checkout
with [R376 dependencies](../r376/README.md) and [R339 fits](../r339/README.md).
Collection 6d971d7. Linux Xeon 8573C CPU 0, 2300 MHz snapshot,
uncontrolled frequency, single BLAS/OpenMP thread. GCC 14.2 -O3,
AVX2/POPCNT retrieval, integer scores and double exponential before
vote rounding. Python 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0.

## Matched acquisition

Seeds 37701–3 × 128 new minimal binary five-state synthetic graphs.
All methods get 36 initial replies then two groups of six. The
simulator sleeps 3 ms per request. H64 calibration per 16 tasks,
1% flips up to length six and 9% above, coupled by reply position.
M uses R374 pair coverage and B plain voting on the same 1024
retrieved candidates. H picks shortest unused words. N uses frozen
R339 float32 MLPs 33901–3 by block, 132988 parameter bytes each,
trained on 4096 R327 graphs per fit at 5% noise and 36 observations.
At 36 and 42 replies N ranks unused words by predicted Bernoulli
variance times squared calibrated reliability. The second pass is
outside the trained observation count. N and H cannot inspect the
bank. Both use the same shuffled tie order as M and B.

Only selection changes. All 48 observations go to the R367 weighted
solver. Each resulting 11-byte DFA runs 128 fresh length-70 words
with zero neural calls. N generates question choices. It does not
generate the table or the executor.

|Policy|Exact by seed|Total /384|Word %|Reuse s|Less waits s|Full s|
|---|---|---:|---:|---:|---:|---:|
|M coverage|118,115,119|352|99.278|10.174|6.581|10.174|
|B plain voting|99,102,108|309|97.835|9.736|6.146|9.736|
|N frozen MLP|77,66,81|224|94.257|7.974|4.383|15.895|
|H shortest|68,61,66|195|92.511|6.538|2.947|6.538|

Reuse sums per-task medians of three randomized repetitions including
acquisition, simulation, construction and execution, plus H64 calibration,
solver binding and applicable setup. M/B charge catalogue setup, N
charges all three loads. Full adds 7.921 s historical data, preparation
and fit time to N. Wait subtraction precedes median aggregation.
Excludes imports, compilation, test generation, validation and archive I/O.
Shared process holds both resources. No isolated peak RAM or energy
claim. Python versus C++ boundaries and historical cost variability limit
architectural interpretation.

## Local H06 decisions

Central 98.8% intervals from 10000 paired cohort draws within seed.

|Contrast|Estimate [interval]|Minimum|Decision|
|---|---|---:|---|
|N−H exact, points|7.55 [2.86,12.24]|5|UNCERTAIN|
|N−M word accuracy, points|−5.02 [−6.30,−3.93]|−1|FAIL|
|N reuse savings vs M|21.62% [19.23,23.89]|10%|PASS|
|N full savings vs M|−56.23% [−60.01,−52.25]|0%|FAIL|

N gained two exact recoveries and lost 130 against M. Median stage
times summed over tasks fell from 1.408 to 0.325 s in acquisition
excluding waits and from 4.865 to 3.852 s in search. Scalar execution
took 0.156 and 0.159 s. Stage medians need not sum to pipeline medians.
No quality-qualified break-even. Retain M at this round budget.

Among 363 tasks with the gold table and a competitor carrying positive
initial mass, N encountered only 36 tail flips versus 110 for M. Yet
339 N tails left a competitor with identical clean tail predictions
versus 84 for M. These are post hoc associations. The bank is used
for this diagnostic only after N selects questions. Next test learning
a joint distribution of candidate answers for coverage scoring instead
of ranking marginal probabilities independently.

Checked 4608 trial records, 96 sampled global optima, 1536 language
products and 196608 labels. Independently replayed neural ranks and
bank selection. R373 distances and R376 summary reproduced exactly.
No teacher inference or general H1–H3 decision.
