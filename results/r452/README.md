# R452 · Operating costs after construction

[Registration](../../research/R452.md) 4f32325 · [Collection](meta.json)
9577b89 · [Analysis](summary.json) 523382a · [Timing pairs](runs.jsonl)
**Expected operating cost PASS vs M, FAIL vs L. Realized cost
UNCERTAIN vs both.** Removing construction changes the conclusion
from R451 on these fresh synthetic draws. S had lower expected
cost on 13/15 timing pairs vs M and 9/15 vs L. With observed
work, counts were 14/15 and 9/15. All 3840000 paired terminal
decisions were certified. No twofold speedup.

Savings in ms per 1280000 requests. Positive favors S. Brackets
are simultaneous conditional intervals. Work only excludes CPU.

|First seed|Control|Expected work only|Expected operating|Realized operating|
|---|---|---:|---:|---:|
|45201|M|196.06|110.57 [102.61, 118.54]|54.96 [−105.03, 214.95]|
|45217|M|114.13|16.28 [6.50, 26.07]|17.91 [−147.85, 183.67]|
|45233|M|211.46|140.54 [131.54, 149.54]|232.41 [76.27, 388.55]|
|45201|L|56.78|57.72 [49.85, 65.58]|63.21 [−56.62, 183.04]|
|45217|L|−39.29|−41.21 [−50.89, −31.54]|−19.65 [−145.53, 106.22]|
|45233|L|48.38|45.84 [36.98, 54.70]|30.45 [−82.82, 143.71]|

M served fastest in each group (median 462–480 ms vs 529–560 S
and 526–540 L). Median expected fractional savings vs M were
only 0.0014–0.0118%. Timing variation reversed that sign in two
groups on individual passes. Against L the middle fit already
lost on expected work before adding CPU. This repeats the direction
of R451 group 45005. Bigger trees can offset the hybrid's advantage
at the cost of 753480 bytes vs S 307682–308786. Prefer M for raw
service speed. Next cross all three fitted assets with the same
input streams and stratify by routing region to distinguish a
fit-specific work reversal from a population change.

## Reproduction

Run `bash scripts/replay_r452.sh /tmp/fresh-r452` with R451
dependencies and the archived same-host binaries. To recompute
statistics alone, copy runs.jsonl and the three NPZ files into
a fresh directory and run `python scripts/report_r452.py DIR`.
No fitting or new label generation. Frozen R451 asset groups
45001, 45005 and 45009 in order. S uses the low-rate specialist
and packed grid. M and L are single CARTs with 836 and 2048 leaves.
All saw the same 11761 teacher rows per group.

R440 synthetic PCG64 draws 45201–45248, 16 consecutive streams
per fit. Five shuffled paired passes per fit share inputs.
One Xeon 8573C core 0, uncontrolled 2300 MHz snapshot, GCC 14.2
-O3 -mavx2 C++17, Python 3.12.14, NumPy 2.3.5. Double rates,
byte actions. One binary restore, 1280000 scalar schedule and
trace computations and one release per worker. Excludes launch,
shared inputs, pipes in blocks of 250, construction and audit.
The computation clock stops for transport, so retained state spans
untimed gaps. No peak RAM, power or neural teacher inference.

R444 timing fields followed by SHA-256 of all emitted policies
and traces. NPZ names give first seed and contain those digests,
per-request traces and expected work. Regenerate inputs with
scripts/r440.py inputs(seed). Verify identical digests on all five
passes. Replay every first-pass trace independently. C++ audit
evaluates zero and one positive probabilities using products of
early and late failure powers outside service. Cross-check every
100th expected value with R431 Python to absolute error below
1e-9. Analysis independently regenerates tapes and verifies that
the observed prefix suffices for the decision.

Operating cost in ns adds measured service time to 40000 times
probe equivalents. Realized equivalents are probes plus rounds
times the third coordinate divided by ten. External price is assumed.
Savings are paired control minus S. Intervals condition on median
paired timing differences and use paired iid request standard
errors with Bonferroni normal adjustment across 12 contrasts,
family target 95%. They exclude timing and fit variability.
