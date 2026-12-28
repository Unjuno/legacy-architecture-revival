# R424 · First service versus existing assets

[Registration](../../research/R424.md) a215c6c · Collection 215752f
· [Host](meta.json) · [Raw](runs.jsonl) · [Analysis](summary.json)

Run `bash scripts/replay_r424.sh /tmp/new-r424` from a full checkout
with R419 dependencies (scikit-learn 1.8.0). Synthetic, fixed grid.
Exclude the 2048 R419 training tuples. Shuffle remaining IDs with
NumPy default_rng(42400), use three disjoint 10000-spec blocks,
shuffle two copies and draw independent 80-bit observation tapes
per request with seeds 42401–3. Previous grid audits included these
specs. This is a new workload on known support.

## Median CPU wall times in ms including one policy execution

|Seed|D recompute|L lazy|P dense|T tree|P prebuilt|T prebuilt|
|---|---:|---:|---:|---:|---:|---:|
|42401|267.23|146.79|626.40|96.56|6.42|7.17|
|42402|270.40|145.66|788.74|107.01|6.01|7.60|
|42403|280.37|150.09|623.03|90.13|5.98|7.30|

**Local H09 PASS.** T saved 26.53–39.95% vs L, the fastest
exact first-service option. All blocks cleared 20%. T traverses
one multi-output CART per request to generate 158 bytes. A common
executor consumes entire batches until two positives or 79 negatives.
No learned calls after schedule emission. P always beat T with
both files prebuilt. The eager cost of making P dominates its
first session. D and L use R419 double DP, L starts empty each pass.

T pays archived R419 teacher labeling, fitting and packing plus
current text conversion and binary write. P pays R422 DP and all
four builds and writes plus R423 dense conversion and write.
These are sums of measured stages across runs. P assumes resident
intermediate bytes. No archive transport, process launch, cold disk,
shared tape generation, peak RSS, external I/O or energy charge.
Session includes setup, warm file reads where applicable, generation
or lookup, validation, and in-memory execution. Raw rows give seed,
pass, arm, setup ns and online ns. Five shuffled passes, single
requests, GCC 14.2 -O3 -mavx2 on Xeon 8573C core 0, uncontrolled
2300 MHz snapshot. Ranges across three coupled fit and stream blocks
are descriptive. No strong neural teacher or H1/H2/H3 verdict.

## When the recommendation reverses

Mean per-request expected relative operating excess was 0.110–0.117%
using R420 long-double costs. A probe equivalent is one observation,
with a round charged at the specification's price in tenths of that
unit. T adds 615–653 expected equivalents per block. Divide L minus
T first-service time by these extra units to obtain 81.64, 62.04
and 91.80 microseconds per equivalent. Above each threshold L wins
if the extra external cost is serial and linear. These are modeled
break-even points, not measured external latencies. The realized
tapes also cost more under T in each block.

The NPZ files contain grid IDs, observations and traces (probes,
rounds, decision) for exact and tree outputs. All 1200000 timed
schedules matched R420, with identical traces across repetitions
and exact arms. Python prefix sums independently verified stop
boundaries and full-tape decisions for both variants on 60000 tapes.
Next test whether a tree with exact fallback on high-risk inputs
reduces excess enough to offset added DP time at a fixed price.
