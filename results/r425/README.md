# R425 · Selective fallback recovers work but misses the cost target

[Protocol](../../research/R425.md) 8207a11 · Collection c5030f6
· [Host](meta.json) · [Timings](runs.jsonl) · [Summary](summary.json)
· [Repeat](repeat_summary.json)

Run `bash scripts/replay_r425.sh /tmp/new-r425` from a full checkout
with R424 dependencies including scikit-learn 1.8.0. Same synthetic
[R424](../r424/README.md) design, permutation seed 42500 and three
disjoint 10000-spec blocks outside R419 training, each shuffled once
as a single multiset of two copies using seeds 42501–3. The grid has
been audited previously. One independent tape per request shared
across methods. H uses lazy exact DP for early positive rates 1–3%
and direct CART schedule generation elsewhere. M uses 17–19% instead.
T always generates and L always uses lazy DP. H and M both pay for
a tree and an initially empty full cache. All execute one schedule
per request with the same fixed executor.

## Avoidable cost in ms at 80 µs per probe equivalent

|Seed|L|T|H|M|H savings vs best other|H exact requests|
|---|---:|---:|---:|---:|---:|---:|
|42501|201.52|153.82|153.28|167.50|0.35%|1702|
|42502|156.14|157.01|151.19|168.67|3.17%|1644|
|42503|216.99|147.08|149.75|160.10|−1.82%|1762|

**Local joint H09/H06 FAIL.** H reduced aggregate expected excess
probe equivalents by 41.55–42.51% vs T. M removed 5.37–5.63% with
1642–1736 exact requests per 20000. Equal grid mass did not produce
identical counts. H mean per-request relative excess was 0.091–0.094%.
The upstream improvement carried into execution but H added 14.74–23.92
ms of CPU wall time vs T. Avoiding 257–267 expected units (rounded)
was insufficient for 5% savings. Repeat savings were 1.43%, −4.50%
and 3.10%, also FAIL. Ranges describe coupled blocks only.

Avoidable cost adds measured CPU stages to modeled serial external
work above the common exact expectation. Each extra probe costs one
unit and each extra round costs the specified price in tenths of a
unit. Multiply expected additional units from R420 by the assumed
ns per unit. Savings percentages use this reduced denominator.
No external latency was measured. CPU includes R419 labeling,
training and packing for T/H/M plus current tree conversion/write,
warm session setup, routing, lookup or generation, validation and
in-memory execution. Shared tape preparation, process startup,
energy, cold storage and peak RAM excluded. No H1/H2/H3 verdict.

Post hoc, run `python scripts/r425_price.py results/r425/*summary.json`.
For each competitor and block, require hybrid cost at most the
competitor cost times one minus the margin. Intersect these linear
constraints on nonnegative unit prices, holding CPU medians fixed.
H tied or beat all alternatives across blocks only at 90.07–93.68 µs
in the primary run. The repeat had no shared interval. Neither run
admits a common price with 5% savings. This finding applies only
to these policies and measured blocks. Next isolate whether allocating
the full 35700-row cache is necessary for just three routed rates.

## Audit

Single Xeon 8573C core 0, uncontrolled 2300 MHz snapshot, GCC 14.2
-O3 -mavx2, double DP, scalar requests, five shuffled passes.
Raw rows give seed, pass, arm, setup ns and online ns. Use the median
sum per block. NPZ contains IDs, tapes x and per-arm traces (probes,
rounds, decision). All 1.2 million schedules per collection matched
R420 references. Python checked both pure traces by prefix counts,
then every routed trace by independent rate masks. The repeat had
identical IDs, tapes and traces. Only timing files are duplicated.
