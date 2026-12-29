# R571–572 · Space versus interactive comparisons

[Prior task](../r569/README.md), [memory protocol](../../research/R571.md)
and [online protocol](../../research/R572.md). Four ordered pairs
of fields, eight distinct eight-bit words, lexicographic winner.
Each run uses 512 fresh groups excluding prior permutation orbits.
R570 replay passed for 2,048 trees before collection.

## R571 · PASS for peak memory

A legal first field partitions the orders into contiguous blocks
in lexicographic enumeration. For each pair, concatenate constant
bits when the first field resolves it and the recursively computed
suffix bits otherwise. Cache by remaining field set. For a word
difference, intersect the masks placing each differing field
before every other differing field. The resulting disjoint masks
identify the earliest difference. Sum masks whose winning bit
belongs to the first word. Dense stores every sum, factor forms
it on demand. Both avoid an explicit order list but still use
2,520 bits per full mask. This does not remove factorial growth.

|Setup|Mean peak KiB|Mean setup ms|Median amortized μs|Mean amortized μs|
|---|---:|---:|---:|---:|
|R570 original|97919.5|610.60|441.91|745.76|
|Recursive dense|97636|88.76|376.78|533.55|
|Factored|78620|3.77|389.50|481.29|

The factored version reduced mean process peak by 19.48% vs
recursive dense. The 10% margin was 9,252 KiB [9,236, 9,268]
at 95% over eight paired blocks. Imports account for roughly
78,000 KiB before setup. VmHWM covers a child through processing
64 groups including resident traces, excluding final serialization
and parent. No subtraction. Timing includes synthesis and 90 local
world-bit decisions plus setup divided by 10,000. Medians reverse
the mean latency ordering between dense and factor. No speed gate.
All three sets of 65,536 masks passed independent positional score
checks, and all 1,536 trees agreed over every possible order.

## R572 · FAIL for extra questions

[Raw summary](../r572/report.json). Both arms use the same
rank callback and log each comparison. Direct precomputes eight
candidate bit masks, discards constant heads and compares remaining
heads by scan. The earliest nonconstant head determines the next
filter. A discarded constant field remains constant on any subset.
Direct needs no order-indexed table. The compiled arm uses the
factored combined policy. These timings differ from R571 because
the rank callback and transcript replace a bit lookup.

|Uses|Compiled μs per group|Direct μs per group|Compiled calls per use|Direct calls per use|
|---|---:|---:|---:|---:|
|1|527.16|26.32|2.631|6.980|
|90|754.80|504.83|2.680|7.084|

With one use the half-time margin was 237.26 μs [208.63, 265.90],
but extra calls averaged 4.350 [4.121, 4.578] vs a limit of one
(paired 97.5% intervals). The local mean ratio of 20.03 belongs
to a build-once, use-once comparison. At 90 uses the ratio
fell to 1.50. A compiled group took 36.94 ms at the high end.
At one use the mean time difference divided by mean extra calls
gives roughly 115 μs per reply for parity under constant added
serial latency. This is modeled. No direct-policy RSS was isolated.
Use direct for inexpensive single local decisions and consider
compiled trees when replies are costly. Next test whether caching
head matches and targeting unresolved rivals can recover the
question budget without introducing a world-indexed table.

Each saved call encodes twice the row-major pair index plus the
Boolean answer. The independent audit recomputes the true winner,
closes the answered relations and verifies that no rival can win
on a field while matching all its predecessors. All 92,160 saved
transcripts passed. The single-use answer is also the first of
90 distinct sampled orders and was checked during collection.

## Reproduction

Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0. One pinned CPU,
integer masks, floating entropy, batch one group. See meta.json
for revisions, clocks and CPU. R571 block files are in process
order, rows follow R569.draw(571) after the 128 training entries.
Report arrays give min, median, max, mean in ns or KiB. R572
ranges omit the mean which is separate. Inputs are resident,
one setup per 10,000 builds, no external delays or energy
measurements. These are synthetic classical controls only.

```sh
export OPENBLAS_NUM_THREADS=1
python scripts/r571.py /tmp/new571
python scripts/check_r571.py /tmp/new571
python scripts/r572.py /tmp/new572
python scripts/check_r572.py /tmp/new572
```
