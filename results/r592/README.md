# R592–594 · Graph size and duplicate marker work

[Earlier contract](../r589/README.md) and protocols
[R592](../../research/R592.md), [R593](../../research/R593.md)
and [R594](../../research/R594.md). Norvig (1989), DOI
10.1207/s15516709cog1304_4, Tables 2–3, Figure 8 and §8.2,
pp. 599–601. R591 replay passed 1,536 batches before collection.
These are synthetic typed graphs. Exact agreement concerns
ordered first witnesses and proposed collisions only. No claim
about semantic acceptance, historical failure or H2/H3.

## R592 · PASS at 128 vertices

Each vertex has 64 outgoing slots. Each of 15 update boundaries
touches half the sources and 1/16 of all slots. The same sorted
slot index serves both arms. Late checks a triple when dequeued.
Early reserves it at first discovery. Timings include preparation,
mutations, marker propagation and proposal output for 16 batches.

|Vertices|Late ms|Early ms|Insertions avoided|10% time gate|
|---|---:|---:|---:|---|
|8|8.164|6.812|77.82%|UNCERTAIN|
|32|39.429|29.376|78.29%|PASS|
|128|197.597|139.124|78.71%|PASS|

At 128 vertices the reduction was 29.6%. The simultaneous
interval on 0.90 times late minus early was 11.13 to 66.30 ms.
Increasing vertex count did not reduce the fraction of duplicate
insertions in this generator. The number of distinct reached
states also grew. The mean maximum retained index containers
grew from 44,104 to 670,079 bytes in both arms. This is not
process RSS. Only 16 graphs per size were sampled.

## R593 · UNCERTAIN for full time

[Results](../r593/report.json) and [primary contrast](../r593/interaction.json).
At 32 vertices keep 16 base slots, then three copies of each
adjacency. Enable zero, one or three extra copies. Inactive
slots use an unrecognized X label. Edits preserve the copies.
Base edges occur before all copies. A duplicate cannot displace
the first queued witness. This is checked across levels on every
version. Each level averaged 46.84 accepted records and 17.74
proposals per batch. Early insertion counts were identical.

|Extra copies|Late insertions|Early insertions|Late ms|Early ms|
|---|---:|---:|---:|---:|
|0|90.39|71.39|4.599|4.733|
|1|177.77|71.39|5.405|5.032|
|3|352.55|71.39|6.692|6.325|

The change in total time saved between three and zero copies
was 0.502 ms [−0.355, 1.359]. Index lengths and update costs
vary despite identical output. A larger reduction in queue
entries did not establish a larger total saving at this precision.

## R594 · PASS for propagation only

[Phase results](../r594/report.json). On fresh groups, the
registered contrast is the change in propagation time saved
(late minus early at three copies minus the same difference at
zero). Wall time savings increased by 0.569 ms [0.422, 0.715].
Thread CPU showed a descriptive increase of 0.556 ms.

|Extra copies|Late propagation ms|Early propagation ms|Late total ms|Early total ms|
|---|---:|---:|---:|---:|
|0|1.347|1.334|4.577|4.533|
|3|2.358|1.777|6.159|5.627|

At three copies early propagation was about 24.7% faster by
elapsed time reduction, while total time fell only 8.7%.
The total contrast was secondary. The median of each phase
is computed independently, so phases need not sum to median
total. Propagation includes deferred index creation. This
comparison cannot attribute all savings to queue operations.
Use early reservation in dense first-witness settings with many
duplicate visits. Do not discard paths when multiplicity matters.
Next compare proposal construction against the existing Table 3
filter while preserving provenance and order, because at three
copies early proposal time (1.946 ms) exceeded propagation.

## Audit and reproduction

Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0. Pinned CPU, one
graph at a time. See each meta.json for revision and hardware.
R592–593 use 8 streams × 2 base graphs, three cold rounds each.
R594 uses 16 streams × 2 graphs and five cold rounds. Typical
times average per-graph medians. Paired seed t intervals are
95%, Bonferroni across levels for the three 10% contrasts.
Interaction tests are separate preregistered endpoints.

Rows in runs.jsonl regenerate via fixture(seed, j, level)
where level is vertices or extra copies. R592–593 timing triples
give total, initialization and explicit updates in ns. R594
vectors give total, initialization, edits, propagation, proposal
and propagation thread CPU ns. Report ranges give min, median,
max. The check command generates queue.jsonl on first audit
and verifies it thereafter. Each pair gives insertions including
origins and maximum queue length per batch. The independent
R1 regular-expression and collision-set checks accompany exact
ordered comparisons to stock on 768, 768 and 1,024 versions.

```sh
export OPENBLAS_NUM_THREADS=1
for n in 592 593 594; do
  python scripts/r$n.py /tmp/new$n
  python scripts/r$n.py /tmp/new$n check
done
```
