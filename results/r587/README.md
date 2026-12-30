# R587–588 · Maintaining ordered marker transitions

[Mutable graph contract](../r585/README.md), [R587 plan](../../research/R587.md)
and [R588 plan](../../research/R588.md). Norvig (1989),
DOI 10.1207/s15516709cog1304_4, Tables 2–3, Figure 8 and
§8.2, pp. 599–601. This is a synthetic graph mechanics test,
not evidence of semantic accuracy, H2, H3 or a historical cause.
R586 replay verified 8,192 batches before registration.

## Replacement interface

In [transition_cache.py](../../experiments/faustus_minimal/transition_cache.py)
bind one search to an adjacency dictionary with mutable lists.
Use only `search.replace(source, zero_based_slot, (label, inverse, target))`
for changes, then call `search(origins)`. The function writes
the graph. Rebind for insertion, deletion, source moves, external
writes or reordering. Use typed string labels, Boolean inverse
flags and hashable vertices. Do not mutate during traversal.

For each directed label the reverse DFA map lists the states
accepting that label and their destination states. Only the
old and new lists can require changes for a replacement.
Eviction drops those cached source-state rows. Sorted patching
stores each source's rows in edge order with parallel slot lists.
Remove the old contribution, then insert the new one in slot
order. The slot disambiguates duplicate edges. Absent sources
need no index update until materialized. Rank masks replace each
position list by an integer. For slot i, the number of set bits
below i is exactly its zero-based rank or insertion position.
List shifts remain linear in row length. Mask work also depends
on the highest occupied slot.

## R587 · UNCERTAIN

Typical ms per 32 batches including all 31 edit boundaries.
Explicit edit time is inside total. Deferred construction is
charged during propagation. Bytes are mean per-graph maximum
index containers at query boundaries.

|Method|One edit ms|Eight edits ms|Explicit edits ms at eight|Bytes at eight|
|---|---:|---:|---:|---:|
|Stock|9.053|10.841|0.035|0|
|Delayed source rebuild|4.022|6.258|0.202|20727|
|Immediate source rebuild|4.109|6.397|1.003|21069|
|Affected row eviction|4.447|6.135|0.239|22931|
|Sorted patch|4.063|5.451|0.294|33876|

At eight edits the 10% margins vs delayed and immediate were
0.181 ms [−0.393, 0.755] and 0.306 ms [−0.318, 0.930].
The point estimates favor sorted patching but neither interval
establishes the saving. Its index was 63% larger than delayed.
With one edit the scheduled work saved little and both upper
margin endpoints were negative. In a diagnostic without any
invalidation, ordered outputs differed from stock on 2,573
and 3,471 of 4,096 batches at one and eight edits respectively.

## R588 · UNCERTAIN

[Fresh groups](../r588/report.json). At eight edits the mean
peak index shrank 24.6% relative to sorted patching. The margin
beyond 20% was 1,479 bytes [1,311, 1,646]. Typical time rose
6.2%. The 5% slowdown allowance left −0.056 ms [−0.357, 0.246],
so the joint decision is unresolved.

|Method|One edit ms|Eight edits ms|Explicit edits ms at eight|Bytes at eight|
|---|---:|---:|---:|---:|
|Delayed source rebuild|3.811|5.464|0.190|19648|
|Affected row eviction|4.251|5.966|0.229|21262|
|Sorted patch|3.829|4.741|0.274|31908|
|Rank masks|4.163|5.033|0.340|24048|

The stale control disagreed on 2,356 and 3,442 batches.
Keep source rebuild as the conservative option at low churn.
At high churn sorted patching is a speed candidate if additional
storage is acceptable. Rank masks still use more memory than
delayed rebuild. Next vary out-degree at fixed vertex count
and changed fraction, checking whether shifts in long lists
erase the advantage over rebuilding.

## Reproduce and verify

Eight fresh seed streams per study, 16 dense R585 graphs per
stream, two edit tapes per graph. Three randomized cold rounds.
The primary contrast uses eight replacements at each boundary.
Typical times average per-graph medians. Intervals use paired
seed means and two-sided 97.5% t limits for each primary endpoint.
Only compare arms within a run. Python 3.12.14, NumPy 2.3.5,
SciPy 1.17.0, pinned CPU, one graph at a time. Each meta.json
records the environment snapshot and code revision. Deterministic
inputs come from r585.tape. Each runs.jsonl entry records seed,
index, edit count, output counts, timing triples in ns (total,
initialization, explicit updates) and separate index size samples.
Report ranges are min, median and max total ns.

Container accounting follows R585. Count dictionaries, owned
tuples and lists including slot list storage. Exclude vertex IDs,
shared DFA labels and scalar slot references' referents. Charge
each rank mask integer even if shared. No peak process RAM,
temporary allocation, power, graph acquisition or semantic
teacher measurement. Full propagation and proposal output
are included. Each audit verifies all 8,192 batches against
ordered stock witnesses and proposals, plus independent R1
regex endpoint and collision sets. Fixture tests cover repeated
labels, different destinations, duplicate slots, unknown links,
invalid positions and high mask bits through slot 512.

```sh
export OPENBLAS_NUM_THREADS=1
python scripts/test_r586.py
python scripts/test_r587.py
for n in 587 588; do
  python scripts/r$n.py /tmp/new$n
  python scripts/r$n.py /tmp/new$n check
done
```
