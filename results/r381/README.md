# R381 · Physical catalogue thinning reduces peak RAM but loses recoveries

[Registration](../../research/R381.md) · [Raw shortlists and results](tasks.jsonl.gz)
· [Workers](meta.json) · [Decisions](summary.json) · [Membership audit](membership.json)

Run `bash scripts/replay_r381.sh /tmp/new-r381` from a full checkout
with prior archives and R379 dependencies. Collection 22c609f.
Linux Xeon Platinum 8573C CPU 0, 2300 MHz snapshot, uncontrolled
clock. GCC 14.2 -O3 AVX2/POPCNT, integer search and double exponential
before rounding votes. One task at a time, one native worker per
size and seed in randomized order, no injected waits.

## Matched experiment

Three fresh synthetic blocks of 128 minimal binary five-state graphs,
seeds 38101–3. Before generating each block sample a graph permutation
using NumPy seeds 381001–3. Retain nested prefixes in canonical order,
all valid masks per retained graph. R314 skips rejected graphs before
allocating their endpoint rows. Full uses the same construction path.
R364 retrieves 1024 tables. R374 midpoint coverage asks 36+6+6
questions. Position-coupled flips at 1% through length six and 9%
above, H64 calibration per 16 tasks. R367 searches the full family
regardless of catalogue size. Each 11-byte DFA predicts 128 fresh
length-70 words. No model calls.

|Retained|Graphs|Index MB|Worker peak KiB by seed|Exact by seed|Total /384|Word %|Native s|
|---|---:|---:|---|---|---:|---:|---:|
|Full|160675|24.277|26272,26696,26648|115,114,123|352|99.209|7.819|
|Half|80337|12.139|14412,14764,14856|105,109,111|325|98.381|6.982|
|Quarter|40168|6.071|8792,8768,8448|104,93,102|299|97.658|6.766|
|Sixteenth|10042|1.545|4004,4064,3924|90,87,104|281|96.918|5.737|

Index MB uses decimal vector capacities and the direct-column map.
Linux VmHWM covers each standalone worker including construction,
simulation, retrieval, search, output and predictions. It excludes
the Python research controller, which separately builds a full index
during exclusion setup. Native totals include three builds and task
timings from the first simulated reply call through label generation.
Exclude fixture preparation, permutation, calibration, I/O outside
setup, compilation and audit. Worker wall times, input preparation,
permutations and calibration costs are recorded separately. One timing
per task and size. No standalone deployment or energy comparison.

## Decisions and limits

- Half worker peak savings 45.14%, 44.70%, 44.25%. PASS at 30% each.
- Half minus full word accuracy −0.828 points [−1.532,−0.189].
  UNCERTAIN at −1.
- Half minus full exact recovery −7.03 points [−9.90,−4.17].
  UNCERTAIN at −5. Eight gains and 35 losses.

Registered 97.5% intervals use 10000 paired draws of 16-task cohorts
within seeds. They condition on three particular catalogues. Smaller
sizes are descriptive. Half reduced summed retrieval from 0.742 to
0.424 s but construction search still consumed 6.002 s. Post hoc,
24 of 27 net lost recoveries came from 207 tasks whose target graph
was omitted (188 to 164). Among 177 retained targets exact recovery
fell from 164 to 161. Neighborhoods changed too, so this split cannot
isolate the removal effect. Keep full coverage where exactness matters.

Verified membership of every retrieved graph by separate enumeration,
96 exhaustive shortlist comparisons, all adaptive choices, 96 sampled
global optima, 1536 language products and 196608 labels. Next test
packing two endpoint values per byte while keeping all graphs and
requiring byte-identical shortlists. Compare with the R315 on-demand
layout. No general teacher or H1–H3 decision.
