# R371 · How often should the classical selector update?

[Registration and preflight failure](../../research/R371.md) · [Traces and banks](tasks.jsonl.gz)
· [Host and solver peaks](meta.json) · [Intervals](summary.json) · [Post hoc counts](redundancy.json)

Run `bash scripts/replay_r371.sh /tmp/new-r371` from a full checkout
with [R369 prerequisites](../r369/README.md). Collection 22a1822,
Linux Xeon 8573C, pinned CPU 0, 2300 MHz snapshot, uncontrolled
frequency, single BLAS/OpenMP thread. GCC 14.2 -O3, AVX2/POPCNT
retrieval, integer costs and double exponential before rounding votes.
No neural model. Three fresh seeds 37101–3, 128 synthetic minimal
binary five-state graphs each. All policies receive the same initial
36 replies and 1024 candidates. R361 ranks unused words by weighted
vote disagreement and reliability. Freeze rankings for 1, 4 or 12
answers, retaining identical tie priorities. R369 noise draws coupled
by position, flip rates 1% through length six and 9% above. R367
uses all 48 replies. The resulting 11-byte DFA runs 128 fresh
length-70 words per task with zero generator calls.

|Refresh interval|Equivalent by seed|Total /384|Word %|Acquisition s|Solver s|Total s|
|---|---|---:|---:|---:|---:|---:|
|A 1|115,121,121|357|99.581|1.039|5.985|7.404|
|B 4|100,106,110|316|98.319|1.027|4.877|6.337|
|F 12|84,89,89|262|96.216|1.091|4.594|6.066|

Totals charge setup once, H64 calibration per 16, acquisition including
retrieval, weighting, search and scalar execution. Exclude compilation,
reference data, archive I/O, validation, unused R362 bank decoding,
process startup and pipes. Worker peaks 1736–1740 KiB exclude
acquisition. No whole-system peak RAM, energy or teacher comparison.

Paired 98.8% intervals from 10000 cohort draws. A−F exact +24.74
points [20.57,28.91] PASS at +5, 97 gains, two losses, 285 unchanged.
A−F word accuracy +3.37 [2.57,4.23] PASS at +1. B−A accuracy
−1.26 [−1.92,−0.62] UNCERTAIN at −1. B saved 14.41%
[9.973%,19.023%] UNCERTAIN at 10%. Single timings capture task
variation with limited protection against machine drift.

A spent 1.108 s more than B in search alone and visited 6.345
million nodes versus 5.597 million. Post hoc, among 4608 tail queries
A/B/F repeated a nonconstant split of the initial positive-mass
candidates 91/327/597 times, counting complementary answers as the
same split. Constant splits numbered 312/127/0 and flips 184/117/103.
Repeated questions about the same split can help under noise. The
candidate set can also change. These counts suggest testing a fixed
batch with duplicate splits suppressed, without attributing the
feedback gain solely to redundancy.

Independent dense vote replay checked every tail choice against
the archived banks. Verified 72 sampled global optima, 1152 product
comparisons and 147456 labels. Retrieval completeness was not
retested. Local H06 evidence only. Retain A for exact recovery.
