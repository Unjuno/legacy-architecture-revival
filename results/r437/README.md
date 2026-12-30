# R437 · Is observing a repeated key worth the delay?

[Protocol](../../research/R437.md) 90cecf0 · Collection 8bca55e
· [Host](meta.json) · [Raw timings](runs.jsonl) · [Results](summary.json)

**Primary H09 local proximity PASS, improvement over fixed controls
UNCERTAIN.** The first-repeat trigger R stayed within the registered
10% overhead ceiling against per-cell hindsight. Its savings over
the fastest fixed choice ranged from −4.73% to 8.35%. The latter
is the more relevant comparison for deciding whether to add a
selector. There is no consistent evidence to replace D.

## Total construction time in ms

|Seed|A exact|D indexed|N after 64|R first repeat|Hindsight A/D|
|---|---:|---:|---:|---:|---:|
|43701|698.52|427.59|479.31|447.83|418.77|
|43702|746.83|476.25|434.76|436.49|471.10|
|43703|679.24|408.34|424.20|417.30|402.20|

Each total sums 12 cell medians. Hindsight takes the faster measured
A or D within each cell. R can beat this restricted comparator
because it is a different algorithm and timings fluctuate. Long
sessions dominate this sum. R's maximum sampled relative expected
operating excess was 0.711%. No external service cost was timed.

R starts exact and marks cacheable R435 half-step keys in a bitmap.
On the first repeated key it allocates an empty directory and uses
it from that request onward. Before switching, exact outputs cannot
simply seed projected rows. N switches on request 65. D always uses
the directory. No selector receives the stream length. Each directory
reserves 11505 slots and a uint16 index. Early rates through 3%
bypass caching. A has no policy cache.

The first repeated key appeared on broad requests 120, 69 and 75
and stress requests 17, 18 and 11. R never switched in the bypass
group. For 10000 broad requests R made 39–76 more solves than D.
For stress it made 10–17 more. R saved no solves relative to D
on any of these three 10000-request workloads. Avoiding directory
allocation when reuse is absent can only recover setup costs there.

## Checks and limits

Run `bash scripts/replay_r437.sh /tmp/new-r437` with R435 dependencies.
[Repeat](repeat_summary.json) PASS and UNCERTAIN again. R saved
−1.62% to 7.29% vs the best fixed choice. Absolute times varied
substantially. Only three paired seed blocks, descriptive ranges.
Next test a lazy directory allocated on the first cacheable request
to eliminate bitmap monitoring without discarding useful hits.

PCG64 seeds 43701–3, R434 broad and stress sampling laws plus a
broad variant with early percentage in [1,3). Independent streams,
nested prefixes 32, 512, 4096 and 10000. Fresh state per prefix.
Five shuffled passes per group. NPZ stores grid triples (early and
late percentages, price index), exact costs and A/D schedules.
Raw fields are seed, group (0 broad, 1 stress, 2 bypass), pass,
length, arm, ns, first directory request (one-based, zero if none)
and solves. Reconstruct R/N from A before the switch and D after
activation. Every collection checked 2635200 outputs against
uncached references. Python verified independent switch positions,
solve counts, original-rate regret and exact Bellman costs.
The repeat reproduced input and reference arrays.

One Xeon 8573C core 0, uncontrolled 2300 MHz snapshot, GCC 14.2
-O3 -mavx2, double DP. Scalar requests include state creation,
monitoring, allocation, construction, copy, validation and release.
Shared I/O buffers, reference generation, audit, process startup,
execution of emitted schedules, peak RSS and energy excluded.
No teacher comparison or H1/H2/H3 decision.
