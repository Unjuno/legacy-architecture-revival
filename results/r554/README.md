# R554 · Caching does not remove the tournament advantage

[Plan](../../research/R554.md) fe4665bb · [driver](../../scripts/r554.py)
ed2de5ad · [raw](runs.jsonl) · [report](report.json) · [host](meta.json)

|Method|Mean calls|95th percentile|Median µs|
|---|---:|---:|---:|
|Scan|45.34|68|244|
|Balanced|23.42|33|234|
|Cached scan|31.01|47|320|
|Cached balanced|23.42|33|292|
|Cached balanced with constant skips|21.74|27|319|
|Cached balanced with proof after each reply|22.58|31|1368|

**PASS** for the cached tournament contrast. It saved 24.5% of
calls relative to cached scanning. **FAIL** for the 10% further
saving from testing sufficiency after every answer. For 0.9 times
reference calls minus test calls, paired mean intervals were
4.491 (4.190–4.792) and −1.509 (−1.646 to −1.371), respectively.
All six methods were exact on all 1024 tasks.

The cache maintains predecessor masks. For an added edge from
a to b, add a and its predecessors to b and every successor of b.
Answer existing implications locally. For the proof variant,
sorting by predecessor count gives a valid linear extension.
Evaluate one provisional winner and apply the R553 sufficiency
criterion. Independent replay reconstructs closure from scratch.
The preceding transcript prefix failed sufficiency in every
nonempty proof run. Since adding true facts cannot undo sufficiency,
these were the earliest possible stops along that particular path.
Changing the path remains an open opportunity.

With local answers, plain balanced merging had the lowest observed
median. With expensive answers the skip variant is attractive.
Using **mean** Python times and a constant added delay per call,
the skip variant versus plain balanced would recover about 97 µs
of extra work over 1.68 saved calls, near 58 µs per reply.
This illustrative crossover excludes any fixed connection overhead
and is not a network measurement. No general speed claim.

    OPENBLAS_NUM_THREADS=1 python scripts/r554.py /tmp/new554
    OPENBLAS_NUM_THREADS=1 python scripts/check_r554.py results/r554

R553 inputs and transcript format, new seeds, shuffled job order.
All 6144 transcripts passed. Timing includes transitive updates,
evidence tests where applicable, local replies and output selection.
Next test whether targeting disagreements among surviving candidates
reduces calls further without paying for a full proof on every step.
