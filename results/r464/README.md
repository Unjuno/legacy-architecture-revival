# R464 · Interleaved service timing

[Protocol](../../research/R464.md) 8e9fb80 · [Host](meta.json)
895050a · [Runs](runs.jsonl) · [Statistics](summary.json) ·
[Repeat ranges](spread.json) 67ddca6

## Design

Same data, accounting, gates and bootstrap as [R463](../r463/README.md).
Both arms load their own grid and tree. A single worker reads a
common 250-row block and alternates first position between blocks.
Each pass begins with the same random order as R463. Both policies
and traces must match archived output bytes by digest. Log rows
contain fit, repeat, length multiplier, arm, setup ns, execution
including release ns, bypass count, measured output digest and two
inherited R463 partition digests. Shared input buffers, transport,
process startup, digesting and audit are excluded. Both models
are present concurrently. This diagnostic cannot measure standalone
memory. Specialized H code and shared cache state also changed.

Run `bash scripts/replay_r464.sh /tmp/new-r464` with R463 prerequisites.
Use a fresh directory containing only a copy of runs.jsonl for
statistics alone, then run `python scripts/report_r463.py DIR` and
`python scripts/check_r464.py DIR`. Xeon Platinum 8573C core 0,
reported 2300 MHz unmanaged, single thread, GCC 14.2 -O3 AVX2
C++17 with contraction disabled, double rates and byte actions,
scalar execution. Python 3.12.14, NumPy 2.3.5. The R465 analysis
ran concurrently on CPU 1 for part of collection. No host isolation.

## Results

All six per-volume gates PASS in this paired diagnostic. Mean U
savings in ms per lifetime after build and service charges at the
assumed 40 µs price. Intervals are paired 99.375% bootstrap intervals
over 24 fits. Last column gives the median within-fit range across
three paired service differences in ms.

|Requests|Expected work|Trace work|Trace wins / 24|Range R463 → R464|
|---|---|---|---:|---|
|80000|6.661 [4.315, 9.039]|6.785 [2.568, 11.080]|19|11.458 → 3.040|
|160000|5.673 [2.301, 8.815]|5.798 [1.491, 10.156]|18|13.432 → 4.780|
|320000|5.163 [2.496, 7.738]|5.288 [0.920, 10.002]|19|35.637 → 9.331|

Both endpoint equivalence tests remain UNCERTAIN. The identical
long minus short contrast −1.497 [−3.998, 1.179] ms extends below
−2 ms. Interleaving coincided with less spread at each volume.
No causal isolation from code or host effects. The archived
standalone result remains inconclusive. All 432 outputs matched,
all 24 input families passed inclusion checks and the raw timing
audit reproduced per-fit net estimates. See [R465](../r465/README.md)
for why even perfect scheduling cannot deliver 2× here.
