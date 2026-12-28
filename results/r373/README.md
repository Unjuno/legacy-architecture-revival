# R373 · Covering candidate pairs before replies arrive

[Registration](../../research/R373.md) · [Raw traces and banks](tasks.jsonl.gz)
· [Environment](meta.json) · [Decisions](summary.json)
· [Post hoc distance counts](distance_checked.json)

Run `bash scripts/replay_r373.sh /tmp/new-r373` from a full checkout
with [R371 dependencies](../r371/README.md). Collection 424504d,
Linux Xeon 8573C core 0, 2300 MHz snapshot, uncontrolled clock.
GCC 14.2 -O3 AVX2/POPCNT retrieval, integer scores, double exponential
before rounding. One BLAS/OpenMP thread, one timed run per task and arm.

Three fresh seeds 37301–3 × 128 synthetic minimal five-state binary
graphs. R371 setup with 36 shared replies, 1024 retrieved tables and
12 further distinct questions. H64 calibration per 16, 1% reply flips
through length six and 9% above, coupled by position. F commits to
the initial ranking. G greedily separates remaining pairs by initial
vote mass and reliability. A updates after each reply. The same
R367 solver uses all 48 observations. Each 11-byte DFA executes 128
fresh length-70 words with no neural calls.

|Policy|Exact by seed|Total /384|Word %|Supply s|Solver s|Total s|
|---|---|---:|---:|---:|---:|---:|
|A adaptive|122,118,124|364|99.443|1.048|5.767|7.062|
|G pair coverage|103,108,106|317|97.965|1.386|5.630|7.261|
|F fixed|92,96,98|286|96.962|0.962|5.033|6.245|

Totals include setup once, calibration, acquisition, weighting, search
and execution. Exclude reference data, audit, archive I/O, unused bank
decoding, compilation, process startup and transport. Solver peaks
1736–1740 KiB exclude acquisition. No system peak RAM or energy claim.

Paired 98.4% intervals from 10000 cohort draws within seed.
G−F exact +8.07 points [2.86,13.54] UNCERTAIN at +5 with 49 gains,
18 losses and 317 unchanged. G−A word accuracy −1.48 points
[−2.11,−0.89] UNCERTAIN at −1. G savings vs A −2.82%
[−7.41,1.78] FAIL at +10%. G spent 0.671 s selecting the last
questions versus A's 0.328 s. The solver saved only 0.137 s.
Keep A under these conditions. Local H06 only.

## Why the proxy can mislead

Post hoc, the fraction of initial pair mass still indistinguishable
after twelve clean predictions was 0.64% G, 3.02% F and 4.23% A.
These ratios pool integer mass products across tasks, so tasks with
more mass contribute more. They ignore the actual answers. For 367
tasks with the true table and a competitor both carrying positive
initial mass, the closest competitor matched the target on every
tail question in 150 G, 315 F and just 86 A cases. Among these ties,
40 G, 83 F and 8 A recoveries failed. The first 36 replies still
matter and the solver can leave the bank. These are associations.
Test one mid-batch update next to see whether redirecting questions
toward surviving candidates closes the gap.

Verified every selection with dense votes and reconstructed prediction
histories, 72 sampled global optima, 1152 language products and 147456
labels. Checked weighted pair sums by enumeration on 24 tasks per arm.
The initial distance.json lacks the later miss histogram. All shared
fields matched. R372 summary reproduced byte for byte.
