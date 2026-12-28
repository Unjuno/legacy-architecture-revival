# R389 · Removing final search buys speed at a coverage risk

[Registration](../../research/R389.md) · [Workers](meta.json) · [Tasks](tasks.jsonl.gz)
· [Audit](audit.json) · [Intervals](summary.json) · [Per-task changes](changes.jsonl)

Run `bash scripts/replay_r389.sh /tmp/new-r389` with a full checkout.
Collection a440862. Fresh synthetic seeds 38901–3 × 128 after excluding
89,357 historical transition graphs. R381, R385 and R388 disjointness
checked directly. Earlier exclusions rely on generation. The full
catalogue can contain targets. All arms share the ordered 1024 rows,
36+6+6 responses and calibrated weights. B uses R383 verified search.
H returns the first minimum in bank order. S breaks bank ties in R367
table order. No neural model is used. This tests a classical shortcut.

|Arm|Exact /384|Correct /49152|Build ms|Native s|Worker peak KiB|
|---|---:|---:|---:|---:|---:|
|B|335|48387|1617.3|2.787|15748–16208|
|H|333|48381|21.5|1.194|15756–16208|
|S|333|48369|51.2|1.224|15756–16208|

H avoided all 2,209,307 B search nodes. Each arm returns an 11-byte
DFA and uses a 13,505,068-byte construction index. Maximum process
peaks matched. Final prediction time was about 5 ms per arm across
all tasks. The 2.33x gain applies to construction plus 128 predictions
per task. It should not be extrapolated to serving a prebuilt DFA.

## H versus B, paired central 98.4% intervals

* Native savings 57.15% [51.77, 61.50], PASS at 50%.
* Word accuracy −0.0122 pp [−0.0794, +0.0692], PASS at −1 pp.
* Exact recovery −0.521 pp [−1.5625, 0], UNCERTAIN at −1 pp.

Only two discordant exact outcomes (zero gains, two losses, 382
unchanged) limit bootstrap resolution. Neither bank policy recovered
389010015 or 389030116. Both targets were outside the bank, unlike
the R388 diagnostic losses. In total 19 targets and five B winners
were absent. Those five cases had strictly higher bank loss. Two
more H tables differed on ties, resolved by S without improving exact
recovery. No bank reranker can return a missing table.

Next test a selective fallback. Bound the cost of an omitted row by
the last bank prefix mismatch count times the smallest response
weight. If this lower bound strictly exceeds the bank minimum, a
canonical bank winner suffices. Otherwise run B. Verify the retrieval
ordering assumption and time the fallback on new graphs.

## Scope and checks

Linux Xeon Platinum 8573C CPU 0, uncontrolled 2300 MHz snapshot,
GCC 14.2 -O3 AVX2 POPCNT, integer DFA costs and double vote mass,
one thread, batch one. 27 isolated workers, three shuffled repeats.
Sum task medians plus median setup per seed. Stage medians need not
add. Includes index setup, simulated replies, retrieval, selection,
candidate verification, construction and 128 length-70 predictions.
Excludes calibration, fixtures, compilation, transport and audit.
No real response waits, power or strong teacher comparison.
Scalar replay checks all bank minima and ties, labels, product
equivalence, zero search visits and identical observations. No
independent proof of global B optimality. Retain B for exact recovery.
