# R388 · Learned ranking fails the direct speed test

[Registration](../../research/R388.md) · [Workers](meta.json) · [Tasks](tasks.jsonl.gz)
· [Audit](audit.json) · [Intervals](summary.json) · [Bank substitutions](bank.jsonl)

Run `bash scripts/replay_r388.sh /tmp/new-r388` with a full checkout.
Collection 4481494. Fresh seeds 38801–3 × 128, excluding 88,973 graphs
through R385. Direct audit of disjointness against R381 and R385.
Earlier exclusions rely on the generator. Full catalogue may contain
the target. Same frozen R339 heads and intervention as [R387](../r387/README.md).
B uses full coverage. S caps the first batch at 64 by weighted loss
and position. H uses predicted agreement before position to break
ties. All use 36+6+6 observations and full verified search.

|Arm|Exact /384|Correct /49152|Selection s|Build s|Native s|Peak KiB|
|---|---:|---:|---:|---:|---:|---:|
|B|346|48615|0.414|1.690|2.881|15760–16216|
|S|340|48399|0.204|1.736|2.715|15580–15724|
|H|346|48587|0.252|2.025|3.210|15608–15868|

H changed membership in 233 cases versus S and questions in 132.
It gained ten recoveries and lost four, leaving 370 unchanged.
Versus B it gained and lost twelve each. Central 98.4% paired intervals:

* H minus S exact +1.56 pp [−0.78, +4.17], UNCERTAIN at +1 pp.
* H minus B exact 0 pp [−2.86, +2.86], UNCERTAIN at −1 pp.
* H savings vs S −18.20% [−31.27, −5.99], FAIL at +5%.

H visited 2,309,800 nodes versus 2,254,627 for S. The R387 direction
reversed. Identical retrieval code also timed differently, so host
variation may contribute. The result applies to this implementation.
H costs more per build here even before the archived 7.921 s training
charge (20.63 ms/build across 384). No positive payback from reuse
under these point estimates. Repeated word execution uses identical
DFA code. Keep the classical full-bank baseline for further testing.

## Can final search be omitted?

Select the first minimum weighted loss in the retrieved bank under
the same 48 replies. Exact results versus full search were B 347
(+3/−2), S 340 (+1/−1), H 346 (+2/−2). The target was absent in
nine tasks. None was recovered by full search in any arm. Every
lost recovery had the target available, implicating selection among
equal minima since a full-search winner cannot have higher loss.
These are offline substitutions. No speed or equivalence claim.
Next test native bank-only execution against verified search on
new graphs with exact and long-word quality gates.

## Measurement

Linux Xeon Platinum 8573C CPU 0, 2300 MHz snapshot uncontrolled,
GCC 14.2 -O3 AVX2 POPCNT, one thread, batch one. Integer transitions,
float32 weights and double accumulation. Three shuffled repeats,
27 processes. Sum task medians and median setup per seed. Stages
need not sum. Includes raw weight loading for H and simulated
responses through 128 length-70 predictions. Excludes unpacking,
fixtures, calibration, transport, compilation and audit. No power
or real wait data. Intervals condition on this host and 24 cohorts.
Independent checks cover S/H first-batch selection, noisy answers,
predictions, language equivalence and exhaustive bank loss. No
independent global optimality proof or strong teacher comparison.
