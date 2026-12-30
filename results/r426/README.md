# R426 · Small fallback cache, expensive first misses

[Protocol](../../research/R426.md) 87518ad · Collection 392dfe5
· [Host](meta.json) · [Sessions](runs.jsonl) · [Resize](resize.txt)
· [Summary](summary.json) · [Repeat](repeat_summary.json)

Run `bash scripts/replay_r426.sh /tmp/new-r426` with [R425](../r425/README.md)
dependencies (scikit-learn 1.8.0). The initial [launcher failure](../r426-launch/README.md)
preceded all measurements. The same R425 workload, fits and price
apply. H reserves 35700 rows. C reserves only the first 3060 rows
because short rates 1–3% occupy that prefix. Both start empty and
use identical indices and DP. O fills C from exact references after
setup with the fill excluded. O is diagnostic only.

|Seed|H resize ms|C resize ms|H session ms|C session ms|O session ms|C avoidable saving|
|---|---:|---:|---:|---:|---:|---:|
|42501|0.563|0.052|21.12|22.30|7.45|2.08%|
|42502|0.557|0.039|20.63|21.66|7.00|−3.18%|
|42503|0.537|0.024|23.64|21.03|7.82|4.45%|

**Local H09 session UNCERTAIN, cost FAIL.** C reduced cache payload
from 5640600 to 483480 bytes (91.43%). The 10% session saving held
in one block. The 5% avoidable cost saving vs the best of lazy DP,
pure tree and middle-rate fallback held in none. A repeat had one
block meeting each criterion (both UNCERTAIN). C preserved H's
0.091–0.094% relative excess. No change to R425's recommendation.

Resize including zero initialization saved 0.51–0.52 ms in the
primary run. Removing 822–881 first misses per stream reduced median
online time by 13.14–14.81 ms (repeat 13.35–14.70 ms). This implicates
the miss path including DP and memory traffic. Preloading also warms
pages. No isolation of arithmetic alone. Next compare exact schedules
precomputed only for the routed prefix with lazy fills over repeated
sessions, charging all creation and persistence.

## Checks and timing

Each run verified 1800000 schedules, checked every routed trace
against independently audited pure traces, and matched archived R425
IDs, tapes and original arm outputs. The old checker still reproduces
the R425 summary. NPZ uses R425 fields plus C and O. Raw timing rows
give seed, pass, arm, setup ns and online ns. Resize rows follow the
same order with pass, arm and nested duration ns (timer only for T).
Five shuffled passes, medians taken separately. Single Xeon 8573C
core 0, uncontrolled 2300 MHz snapshot, GCC 14.2 -O3 -mavx2,
scalar requests, double DP, warm files. Avoidable cost includes
R419 training stages, local conversion and write where applicable,
session time and modeled excess at 80 µs per equivalent. External
latency, peak process memory and energy unmeasured. Three reused
blocks give descriptive ranges only. No H1/H2/H3 decision.
