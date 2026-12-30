# R431 · A fixed two-bin grid beats the learned hybrid

[Protocol](../../research/R431.md) 23b49a6 · Collection 02e905b
· [Host](meta.json) · [Timing rows](runs.jsonl) · [Results](summary.json)
· [Repeat](repeat_summary.json) · [Grid tails](tail.json)

**Local H09 PASS.** At 30% turnover, Q saved 63.60–64.82% of
avoidable cost vs the cheaper of exact lazy DP A and learned hybrid
B (B in each block). The repeat saved 63.21–64.49%. The high
turnover result in R430 does not establish a need for learned
generation. Use Q here when mean regret matters and the DP solver
and known two-rate specification are available.

## Mechanism

All policies use the same 158-byte format and executor. Like B,
Q and G solve exactly for early rates 1–3%. Else Q retains the
early rate and round price, replacing late percentages 1–17 by 9
and 18–35 by 26. Increment a representative by one if it equals
the early rate to stay in the grid. G uses centers of seven bins
of five. Solve each representative once on demand. Late rates
affect only the final 16 probes and many requests stop earlier.
This domain knowledge and solver access are essential assumptions.
B learns all nonfallback actions from 2048 labeled specs. Q uses
1920 representative solves beyond the same fallback, G up to 6720.
Q allocates 4980 rows (786840 bytes), G 9780 (1545240 bytes).
B uses 483480 cache bytes plus 321448–321816 tree bytes. These
are payloads, not peak memory. No model is used by Q or G.

## Eight sessions of 20000 requests per block

CPU wall time and avoidable cost in ms. The latter adds modeled
expected excess work at 80 µs per probe equivalent. Q savings
in the full scenario including common observations are about 0.093%
vs B. No external latency measurement or teacher-speed claim.

|Seed|A CPU|B CPU|Q CPU|G CPU|B avoidable|Q avoidable|G avoidable|
|---|---:|---:|---:|---:|---:|---:|---:|
|42901|509.53|202.95|114.40|202.49|435.04|153.06|208.71|
|42902|529.72|209.92|122.60|193.32|444.88|161.95|199.61|
|42903|547.91|210.24|120.10|207.23|442.27|158.26|213.32|

Mean relative expected excess was 0.00679–0.00695% Q, 0.00107–0.00111%
G and 0.09252–0.09438% B. The finer grid reduced error but required
9356–9384 solves vs 4558–4585 Q. A post hoc census of all 35700
specs found nine Q errors above 1%, p99 0.153% and worst 1.259%
at early 4%, late 1%, round price 2.9. The mean gate gives no
per-spec guarantee. Next test whether extending exact routing by
one rate point controls this tail at acceptable cost on a fresh
workload. No historical or general H1/H2/H3 verdict.

## Reproduction

Run `bash scripts/replay_r431.sh /tmp/new-r431` and
`python scripts/r431_tail.py` with R430 dependencies including
scikit-learn 1.8.0. Analysis commit 66b71cc. Reused R429 high-turnover
IDs, observations, exact and hybrid traces agreed bytewise. NPZ adds
Q/G traces. The repeat reproduced all arrays. Each collection checked
9600000 schedules against R420 rows. Independent prefix counts
verified Q/G traces. Closed-form batch probabilities evaluated the
policies at original rates and matched exact and tree reference
costs to 1e−9 absolute tolerance. Set differences checked misses.

R427 timing fields, five shuffled passes, median cumulative wall
time. A/B retain R430 cache behavior. B pays historical training,
local conversion and write and each session's tree read. A/Q/G
pay allocation and online solves. Shared inputs, audit data, process
startup and energy excluded. One Xeon 8573C core 0, 2300 MHz snapshot
uncontrolled, GCC 14.2 -O3 -mavx2, double DP, scalar requests.
Ranges across three coupled blocks only. Synthetic, previously
examined support. No independent population inference.
