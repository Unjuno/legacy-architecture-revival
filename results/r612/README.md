# R612 | Editing WordNet parent links during reverse-index reuse

[Protocol](../../research/R612.md) · [Static baseline](../r610/README.md) · [WordNet notice and query definitions](../r602/README.md)

Synthetic disruptions to a real graph. Each of 12 seeds draws 1,024 distinct non-root noun synsets uniformly and selects a parent occurrence per child. Four streams use the original graph, a graph missing 512 links, a graph missing a disjoint 512 links, then the original again. This exercises 1,024 deletions and 1,024 restorations per seed. The archive stays unchanged. Each stream also changes the five-bit target tuple according to R607. No new arbitrary edge insertions, cycles, concurrent updates or natural-language gold labels.

## Results

Times are mean ms over four streams of 69,632 queries each on the loaded graph. First setup, graph writes and target updates are components of total wall time. Peak is median worker high-water RSS.

| Route | First setup | Parent writes | Target updates | Total wall | Thread CPU | Peak KiB |
|---|---:|---:|---:|---:|---:|---:|
| Repair reverse lists | 66.47 | 2.56 | 151.54 | 681.94 | 679.27 | 145916 |
| Rebuild reverse lists | 70.24 | 4.20 | 147.48 | 898.43 | 897.71 | 146684 |
| Forward memo | 0.02 | 2.21 | 7.13 | 816.98 | 814.94 | 144252 |

* **PASS versus rebuilding.** Paired fractional time saved was 23.68% [15.07, 32.29]. Updating the reverse lists themselves took 2.11 ms on average, in addition to forward writes. Rebuilding includes intermediate teardown and reindexing. Both routes reconstruct the target-specific descendant sets at each stream start.
* **UNCERTAIN versus memo.** Savings were 16.35% [2.64, 30.07]. The interval crosses the prespecified 10% threshold. Forward memo had the lowest observed median peak. Small memory differences are descriptive. No H2 timing or memory gate tested.

Paired 97.5% t intervals use 12 workload ratios. Repeated keys are not independent samples. Total includes initial setup, mutations, target changes, queries, output materialization and target cache clearing. Parent extraction and parsing took 973.25 ms once. Input generation, process launch, memory snapshots, serialization and final destruction are excluded. One pinned CPU, uncontrolled frequency, Python integers and collections, one lemma at a time. Copy-on-write pages, allocator state and timing variability limit extrapolation.

## Error propagation and verification

All three routes matched independent forward ancestor evaluation for 3,342,336 positions. Counterfactually using unchanged links with the same target tuple would produce 4,127 and 3,741 wrong masks in the two disrupted streams, respectively. Combined this is 7,868 of 1,671,168 positions (0.471%) and 7,874 excess bits. Deletion-only graphs cannot gain paths. The stale comparison used original-graph answers on identical inputs, without timing a stale worker. The restored stream had zero differences. This error rate depends on the disruption sampler, target selection and all-sense aggregation.

The graph audit checks forward and reverse edge multiplicities on all 48 versions, exact restoration of parent tuples, alternate paths and duplicate parent occurrences. Appending a restored child can change reverse list order. The downstream descendant sets ignore order. This result does not establish ordered provenance parity for a marker executor.

## Reproduction

Run from repository root. Use a fresh collection path and the versions in meta.json. Replace results/new612 with results/r612 to audit archived measurements.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
curl -fLsS https://wordnetcode.princeton.edu/3.0/WNdb-3.0.tar.gz -o /tmp/wn602.tar.gz
python scripts/r612.py results/new612 /tmp/wn602.tar.gz
python scripts/check_r612.py results/new612 /tmp/wn602.tar.gz
python scripts/verify_r612_graph.py /tmp/wn602.tar.gz
```

Each runs.jsonl.gz line stores one seed and the common output bytes as hex by stream and segment. Setup is wall and thread CPU ns. Times contain target update, stream wall and thread CPU ns. Edit pairs are parent write and reverse repair ns (timer overhead when unused). Memory snapshots give RSS, private pages and peak KiB. report.json gives total minimum, median and maximum. stale.json lists wrong masks and per-slot excess and missing flags by segment. Raw inputs regenerate from the archive and seeds.

Use list repair for this fixed-volume workload when maintaining a reverse map. Next vary edit locality and parent fan-out at a fixed edit budget. Removing a child scans its parent's list, so uniform child sampling can obscure expensive hub updates.
