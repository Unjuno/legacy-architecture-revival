# R429 · Reuse changes which schedules pay off

[Registration](../../research/R429.md) adbe7ce · Collection 3525460
· [All prefixes, modeled totals and decisions](summary.json)

**Local H09 reversal PASS** across three paired workload blocks.
With a fixed working set, exact persistent DP (L) saved 46.24–49.92%
of avoidable cost vs the better of the persistent hybrid (P) and
pure CART generator (T). Replacing 3000 specs each session reversed
the ranking. P saved 15.59–17.48% vs L with mean relative expected
excess of 0.0925–0.0944%. Both preregistered endpoints passed.
At 2000 replacements L led by 1.02–4.54%, below the 5% margin.
These points do not identify a precise crossover.

## Eight-session costs in ms

Medians across the three block medians, rounded. Savings above use
within-block comparisons. L is exact so its CPU and avoidable costs
coincide. P routes only early rates <=3% to persistent exact DP.
T and P use R419 trees for all other cases.

|Replaced per session|Unique specs|L CPU|P CPU|T CPU|P avoidable|T avoidable|
|---|---:|---:|---:|---:|---:|---:|
|0|10000|204.37|162.01|146.35|398.05|553.42|
|2000|24000|417.19|200.18|154.65|434.11|555.25|
|3000|31000|517.67|204.87|153.46|436.96|552.02|

T always won on CPU alone. R428 pricing adds 80 µs per expected
excess probe equivalent to CPU time. L has no excess, and on a
stable workload has no subsequent misses or dirty writes. High
turnover forces more DP calls and full-array writes. This design
does not isolate those two effects. Restoring the shared expected
observation baseline reduces the stable L advantage to about 0.064%
and the high-turnover P advantage to about 0.027–0.030% of total
scenario cost. External latency is assumed. No measured service
speedup or H1/H2/H3 decision. Next isolate write amplification
with a persistent in-memory control before assuming a universal
preference for generation under changing workloads.

## Reproduction and checks

Run `bash scripts/replay_r429.sh /tmp/new-r429` in a full checkout
with R428 dependencies including scikit-learn 1.8.0. See [0](0/meta.json),
[2000](2000/meta.json) and [3000](3000/meta.json) for environments.
Each directory includes runs.jsonl in [R427 format](../r427/README.md)
and NPZ files with IDs, packed observations, and traces H (P), T and
X (L). Training exclusion from R419, permutation seed 42700 followed
by per-block seeds 42901–3, paired fits 41911–3. In each session
a window of 10000 specs slides along the permutation. Duplicate
and shuffle for 20000 requests. The independent draw checker
reconstructed every position and both observation segments from
shared uniforms. First-session inputs and traces matched across
conditions. All 21600000 timed schedules matched references.
Prefix sums checked stop boundaries and set differences verified
miss counts. R427 and R428 archived summaries reproduced unchanged.

Five shuffled passes per trajectory, median cumulative CPU wall
time including applicable historical training, conversion, binary
writes, warm reads, setup and one fixed execution per request.
Condition order 2000, 0, 3000 may confound host drift. Xeon 8573C
core 0, uncontrolled 2300 MHz snapshot, GCC 14.2 -O3 -mavx2,
double DP and scalar requests. No forced sync, cold disk, process
startup, audit, shared data creation, energy or peak RAM charges.
Synthetic fixed grid, descriptive paired ranges only.
