# R585–586 · Updating marker graphs

[R584 static workload](../r584/README.md) and registered
[R585](../../research/R585.md) and [R586](../../research/R586.md)
protocols. Norvig (1989), DOI 10.1207/s15516709cog1304_4,
Tables 2–3 and Figure 8, pp. 599–601. This tests the repository's
finite marker mechanics on supplied graphs. No interpretation
accuracy, KODIAK agenda decision, language acquisition, H2 or H3
claim follows. R584 replay passed all 8,192 batches and 1,200
regenerated R1 graphs before collection.

## Cache contract

Use the opt-in factories in
[transition_cache.py](../../experiments/faustus_minimal/transition_cache.py).
For each mutable graph, keep a dedicated search function. After
editing its adjacency lists, call `search.invalidate(changed_sources)`
before the next query. Include both endpoints as sources when
also materializing inverse edges, and both old and new sources
when moving an edge. Use `search.invalidate()` if the touched
sources are unknown. Keep the graph unchanged during search.
The stock function needs no invalidation. Existing defaults stand.

Only adjacency at a source and the recognizer state determine
its one-step successors. Updating one adjacency does not invalidate
lists at other vertices. Full propagation restarts for every batch,
including the visited set and ordered witnesses. A closure or
path cache would require a different invalidation proof.

## R585 · PASS at one edit

128 paired dense R584 graphs, 32 origin batches, 31 updates.
Within a boundary select distinct edge slots without replacement.
Replace label, direction or destination while preserving source
and slot order. One and eight edits are separate random tapes.
Three cold rounds, random method order. Values below average
per-graph medians. Update time is included in total and records
explicit work only. Lazy reindexing during traversal is in total.
Bytes are mean per-graph maxima at batch boundaries.

|Method|Total ms, one edit|Update ms|Index bytes|Total ms, eight edits|
|---|---:|---:|---:|---:|
|Stock|9.314|0.013|0|10.422|
|Clear all lazy rows|8.571|0.256|12075|10.178|
|Invalidate changed sources|5.099|0.084|16424|8.911|
|Refresh changed sources eagerly|6.117|1.186|27748|12.388|

The 10% margins vs stock and full clear were 3.283 ms
[1.661, 4.905] and 2.614 ms [1.833, 3.396]. Both corresponding
intervals for eight edits crossed zero. Do not extrapolate
the gain to frequent changes. A post hoc negative control kept
stale lazy lists. Ordered outputs differed in 2,786 of 4,096
batches at one edit and 3,581 at eight, counting the unedited
first batches in both denominators. The diagnostic counts any
path or proposal discrepancy, not necessarily a meaning change.

## R586 · UNCERTAIN at one edit

[Independent measurements](../r586/report.json). Reverse the
fixed DFA transition dictionary into a map from a directed link
to all applicable state transitions. On loading a source, visit
its edges once in original order, appending to each applicable
row. Build on first use (delayed) or immediately on edit. This
is deterministic compilation. No language model or learned
generator intervenes. The common search loop remains unchanged.

|Method|Total ms, one edit|Index bytes|Total ms, eight edits|Index bytes|
|---|---:|---:|---:|---:|
|Stock|9.037|0|9.649|0|
|State lazy, local invalidation|4.948|15616|8.487|16144|
|State eager|5.840|26857|11.755|27652|
|Link delayed|4.466|18970|5.886|19592|
|Link immediate|4.755|19024|5.676|19830|

For delayed vs stock the 10% margin was 3.668 ms [2.468,
4.867]. Against local state invalidation it was −0.013 ms
[−0.562, 0.537], leaving the joint gate unresolved. At eight
edits the corresponding secondary margins were 2.798 and
1.752 ms. These data favor local state invalidation when
index storage matters. Delayed link construction looks more
promising under frequent changes at the cost of more retained
rows. Next confirm on fresh high-edit tapes including a strong
incremental control repairing only affected directed labels.
The stale diagnostic disagreed in 2,556 and 3,519 batches,
respectively. All valid arms matched across both experiments.

## Audit and reproduction

Eight independent streams per run, 16 graphs per stream.
Intervals use paired seed means, 97.5% t per primary control.
One pinned CPU, Python 3.12.14 integer states, NumPy 2.3.5,
SciPy 1.17.0. Clock snapshot and revision in each meta.json.
Each runs.jsonl row identifies a deterministic tape by seed,
graph index and edit count. It stores per-batch output counts,
all three timing triples (total, initialization, explicit edits
in ns) and retained bytes from a separate replay. Report ns
ranges give minimum, median and maximum total. Index accounting
uses sys.getsizeof on dictionaries and owned list and tuple
containers. Borrowed graph data, static states, traversal scratch,
function objects and process peak memory are excluded. This
is not a bound on allocation spikes during refresh.

The audit compares ordered accepted records and collision lists
with stock at every version. It independently constructs endpoint
and collision sets using R1 regular-expression search and pair
enumeration. Shared source transcription errors remain possible.
Additional fixtures exercise empty sources, additions, duplicate
links, cycles, deletes, inverse paths and whole-cache resets.

```sh
export OPENBLAS_NUM_THREADS=1
python scripts/test_r586.py
python scripts/r585.py /tmp/new585
python scripts/check_r585.py /tmp/new585
python scripts/r586.py /tmp/new586
python scripts/r586.py /tmp/new586 check
```
