# R610–611 | How much is a reusable reverse index worth?

[Earlier comparison](../r608/README.md) · [WordNet notice and definitions](../r602/README.md) · [R610 plan](../../research/R610.md) · [R611 plan](../../research/R611.md)

WordNet 3.0 noun reachability, synthetic workloads. Each of 12 seeds yields four independent request streams of 17 segments × 4,096 keys. The R607 schedule changes the target tuple 16 times per stream. Clear all target results at boundaries. Only the target-independent map from parent to children persists. This tests index lifetime on a static graph with changing questions. No graph edits, free-text parsing, learned teacher or inference about H1–H3.

## R610 | PASS on both timing endpoints

Mean cumulative wall ms from a loaded graph. The charged columns include one reverse index build. Resident time excludes the setup measurement on the same run. No additional warm-start experiment is implied.

| Method | Setup | One stream | Two | Three | Four | Four resident | Median final private KiB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Descendant sets | 75.05 | 271.66 | 409.34 | 538.07 | 663.00 | 587.96 | 45,130 |
| Bit repair | 61.75 | 246.10 | 382.63 | 535.64 | 688.91 | 627.16 | 46,390 |
| Forward memo | 0.03 | 283.33 | 485.06 | 686.55 | 884.98 | 884.95 | 39,158 |

Relative to forward memoization, sets saved 32.83% [23.31, 42.34] resident and 24.26% [12.90, 35.63] charged. Paired 97.5% intervals use 12 seed ratios. Sets won 12 and 11 seeds respectively. This does not guarantee a win for one stream. Initial page warming, scheduling and workload variation can change the ordering. The parent paid 1,169.59 ms to extract and parse once. Memory includes copy-on-write pages. Median peak KiB was 144,672 for sets versus 143,008 for memo. No memory advantage established.

All three methods matched on 3,342,336 workload positions. Independent ancestor sets verified every stored answer byte. Repeated vocabulary and the same sequence of targets limit generalization.

## R611 | PASS for reuse versus rebuild

Paired intervention on the same request streams, with fresh randomized workers. Switch only the lifetime of the Sets engine. Rebuilding includes release of each intermediate map. Both routes discard the last engine outside timing. Mean wall time for four streams including initial setup was 661.48 ms for reuse, 906.09 ms for rebuilding and 958.27 ms for memoization. Thread CPU means were 659.36, 903.38 and 956.28 ms. Paired savings from reuse were 24.60% [13.64, 35.55] at 95% confidence.

In five seeds retaining the map turned a loss against memo into a win. Seven already favored sets before reuse. None switched the opposite way. Index lifetime matters but cannot fully explain differences from R609. The seed counts are descriptive and R611 reuses R610 data. Output equality was checked against the independent R610 replay. No new accuracy sample was collected.

For this four-stream high-volume schedule keep the reverse index if the graph is static and extra private memory is available. R609 supports demand memoization at low volume. A useful next falsifier is to introduce parent-edge revisions and charge invalidation, then compare against fresh memoization on the revised graph.

## Reproduction

Use versions from each meta.json. Fixed CPU affinity, uncontrolled clock, Python integer and collection operations, one lemma per call. One isolated fork per seed and method. Excludes scheduling, input generation, snapshots, serialization and final teardown. Each compressed JSON line contains seed, shared hex output per stream and segment, plus method records. Setup records wall and thread CPU ns. Stream records contain target updates, total wall and thread CPU ns. Memory triples give RSS, private clean plus dirty and child high-water KiB before setup, after setup and after each stream. Reports include minimum, median and maximum. R611 transition keys indicate wins over memo before and after reuse.

From repository root use fresh paths for collection, or results/r610 and results/r611 on check commands for archived verification. R611 compares to the frozen R610 records in the repository.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
curl -fLsS https://wordnetcode.princeton.edu/3.0/WNdb-3.0.tar.gz -o /tmp/wn602.tar.gz
python scripts/r610.py results/new610 /tmp/wn602.tar.gz
python scripts/check_r610.py results/new610 /tmp/wn602.tar.gz
python scripts/r611.py results/new611 /tmp/wn602.tar.gz
python scripts/r611.py results/new611 /tmp/wn602.tar.gz check
```
