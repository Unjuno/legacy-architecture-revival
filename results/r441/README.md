# R441 · Price drift and cache retention

[Registration](../../research/R441.md) 223227e · Collection 89cc3db
· Analysis 04fb9a2 · [Cumulative results](summary.json)

Run `bash scripts/replay_r441.sh /tmp/new-r441` with [R440](../r440/README.md)
dependencies. M replays original demand. S sorts each 80000-request
trajectory by price into four equal groups and shuffles within groups
using PCG64 with stream seed plus 100. Requests carry their own tapes.
No sorting time is charged because ordering defines the workload.
Compare four sessions of 20000 each under M and S, paired in order
M/S, S/M, M/S for seeds 44001–3 and R419 fits 41911–3.

L retains a lazy half-step quantized DP cache. C uses the same
algorithm and empties the cache before each session. T generates
schedules with CART and B substitutes exact DP at early rates
through 3%. All run the same count-based executor once per schedule.
Avoidable cost includes CPU time and 80 µs per expected extra probe
equivalent. The price defining the quartiles is a separate quantity,
the per-round charge in probe equivalents. External latency remains
a modeling assumption.

## The value of retention depends on cross-session overlap

**Retention contrast PASS. Advantage over learned methods UNCERTAIN.**
With mixed traffic L saved 52.32–55.82% vs C. Grouping price ranges
cut that benefit by 54.38–77.88 percentage points, exceeding the
20-point threshold in every pair. At four sessions L beat the
cheaper of T and B by at least 5% in only one shifted block.
CPU time alone favored T across both orderings.

|Seed|L solves either order|C mixed solves|C shifted solves|L saving vs best T/B mixed|L saving vs best T/B shifted|
|---|---:|---:|---:|---:|---:|
|44001|15521|37148|15750|14.88%|−6.82%|
|44002|15545|37127|15799|16.84%|13.48%|
|44003|15418|36995|15686|13.46%|−38.30%|

Prices within a session became more concentrated. That made a
fresh cache nearly as effective as a retained cache in solve count.
Keeping every key made L's total solves invariant to order, while
its measured shifted wall time ranged from 283 to 471 ms. This
dispersion makes a timing-only explanation in terms of key reuse
unreliable. Input order also changes locality, and the CPU clock
was uncontrolled.

## Checks and limitations

The permutation audit matched original R440 arrays and all reordered
policies, tapes, optimum values and traces. Independent R440 checks
verified tree traversal, cache occupancy, original and projected
Bellman costs and stops. Primary collection checked 9600000 timed
outputs. Seeds are reused, prefixes dependent, ranges descriptive.
This design changes order without introducing unseen support.

Each M or S directory holds host metadata per seed, combined raw
timings and R440-format NPZ archives. Per-seed staging directories
contain the original timing fragments. Five shuffled trajectories,
median cumulative times, one Xeon 8573C core 0, GCC 14.2 -O3 -mavx2,
double DP, scalar requests. R419 creation charged once for T/B.
Includes warm load, setup, construction, validation, in-memory
execution and release. No peak RSS, energy or external timing.
Metadata records HEAD during collection. The analysis commit
added checks without changing the running worker. No H1/H2/H3 claim.

A [post hoc shifted repeat](repeatS/blocks.json) in reverse seed
order gave L savings of 10.98%, 17.95% and 8.71% vs the cheaper
learned alternative in original seed order. Savings vs C were
−0.83%, 8.97% and −0.84%. All reference arrays matched. This
sensitivity check does not replace the uncertain primary verdict.
Next test genuinely new key support with a fixed cache capacity
and explicit eviction to measure the cost of discarding rows.
