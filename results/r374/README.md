# R374 · Midpoint answers recover most word accuracy at extra CPU cost

[Registration](../../research/R374.md) · [Raw](tasks.jsonl.gz) · [Environment](meta.json)
· [Decisions](summary.json) · [Switches](switches.json) · [Latency scenarios](rounds_ns.json)

Run `bash scripts/replay_r374.sh /tmp/new-r374` from a full checkout
with [R371 prerequisites](../r371/README.md). Collection 758e4f9.
Linux Xeon 8573C pinned CPU 0, 2300 MHz snapshot, uncontrolled clock,
one BLAS/OpenMP thread, GCC 14.2 -O3, AVX2/POPCNT retrieval,
integer scores and double exponential before rounding votes.

Three new seeds 37401–3 × 128 minimal binary five-state synthetic
targets. Shared 36 replies, 1024 candidates and 12 more questions.
H64 calibration per 16 tasks, 1% flips through length six and 9%
above, coupled by position. R367 uses all 48 observations. Each
11-byte DFA executes 128 uniform length-70 words without neural calls.

F freezes plain disagreement scores. B updates once after six.
A updates every reply. G freezes masses for R373 pair coverage.
R also freezes masses but starts a new partition after six. M
starts the same new partition with masses updated from the replies.
The M−R comparison isolates using those replies at the same reset.

|Policy|Exact by seed|Total /384|Word %|Supply s|Solver s|Total s|
|---|---|---:|---:|---:|---:|---:|
|A adaptive|121,121,122|364|99.622|1.083|5.848|7.221|
|F fixed|94,97,96|287|96.680|1.018|4.766|6.072|
|B midpoint|103,104,104|311|97.892|1.033|5.189|6.513|
|G coverage|108,108,105|321|98.602|1.944|5.428|7.656|
|R reset only|105,105,101|311|98.059|1.408|5.412|7.101|
|M reset and update|116,117,116|349|99.219|1.336|6.004|7.637|

Totals include setup, calibration, acquisition, weighting, solver
and execution. Exclude reference labels, validation, unused bank
decoding, archive I/O, compilation, startup and process transport.
Solver peaks 1736–1740 KiB exclude acquisition. No full-path RAM,
energy or teacher comparison. One timing per arm and task.

Paired central 99% intervals, 10000 cohort draws within seeds.
Quality differences in percentage points.

|Contrast|Estimate [interval]|Minimum|Decision|
|---|---|---:|---|
|B−F exact|6.25 [3.39,8.86]|5|UNCERTAIN|
|M−R exact|9.90 [5.99,14.06]|5|PASS|
|M−G exact|7.29 [3.91,10.68]|5|UNCERTAIN|
|M−A word accuracy|−0.403 [−0.798,−0.069]|−1|PASS|
|M savings vs A|−5.76% [−14.66%,2.49%]|10%|FAIL|

M rescued 45 and lost seven versus R. In a post hoc breakdown, 143
targets were in the bank but initially behind the best weighted cost.
They account for 38 gains and one loss. The other 241 account for
seven gains and six losses. These groups depend on the gold labels.
M lost 15 net exact recoveries against A despite passing the word
margin. Keep A locally. This is local H06 evidence only.

## Conditional latency calculation

The current simulator answers individually. Consider a future service
accepting simultaneous questions with a fixed extra delay per round,
no per-word overhead or overlap and unchanged compute. Let a and m be
observed mean pipeline times in ns/task, c the common prefix rounds
(integer), L the additional ns/round and f the desired dimensionless
M/A time ratio. Solve m+(c+2)L ≤ f[a+(c+12)L]. With positive
denominator, minimum L = (m−fa)/(f(c+12)−c−2) for these positive
gaps. A nonpositive denominator gives no solution here (null).
For c=1, equality requires 0.108 ms and 10% savings requires 0.341 ms
per round. These point scenarios predict no local speed advantage.
Test actual batched delivery with controlled delay and repeated clocks
before making a deployment claim.

Verified matched 42-answer prefixes within each comparison family,
all tail choices by dense replay, 144 sampled global optima, 2304
language products and 294912 labels. R373 summary reproduced exactly.
