# R602–603 | Acquisition cost on a real noun graph

[R602 protocol](../../research/R602.md) · [R603 protocol](../../research/R603.md) · [WordNet notice](../natlog_wordnet_lookup_resource_preflight_20261210_attempt002/LICENSE_NOTICE.txt) · [source boundaries](../../research/FAUSTUS_IMPLEMENTATION_EVIDENCE_MATRIX.md)

Real WordNet 3.0 graph, synthetic request distribution. The task asks whether any sense of an indexed noun reaches each first indexed noun sense of animal, plant, artifact, person and location, including equality. The high bit represents animal. The existing NatLog direct reader loads 117,798 lemma keys and 82,115 synsets. All-sense aggregation can mix incompatible meanings. Exactness here is agreement with a graph operation. No sentence-level gold, FAUSTUS agenda decision, historical-cause evidence or H1–H3 finding.

## R602 | UNCERTAIN on twofold savings

16 disjoint blocks of 512 history and 256 test lemmas. R601 depth-three trees infer the remaining two flags from empirical counts. Each point probe traverses the graph until a match or exhaustion. Shared traversal visits each reachable synset at most once per lemma and checks all targets. Compiled lookup takes the bitwise union of precomputed sense flags.

| Arm | Exact masks | Fit and first query µs | Fit and 256 queries ms |
|---|---:|---:|---:|
| Enumeration | 95.07% | 309.49 | 1.980 |
| DP | 95.07% | 88.46 | 1.631 |
| Five point probes | 100% | 12.16 | 2.391 |
| Shared traversal | 100% | 5.18 | 0.790 |
| Compiled | 100% | 2.40 | 0.178 |

Shared saved 50.72% [45.20, 56.24] relative to DP. The interval crosses the preregistered 50% gate. Both policies made the same 202 errors in 4,096 tests. Combining the probes changed the available operation and eliminated the need to guess. The narrower point interface may still matter if graph access is denied. These times exclude mean history acquisition of 2.457 ms per block for the two learned-from-counts routes, their shared lattice setup of 2.377 ms, enumeration's additional 15.752 ms and the compiled route's 51.742 ms preparation. Extraction and parsing took 916.35 ms together. Method timings average three-round block medians. All arms initially shared a process with the compiled cache resident. R603 separates them.

## R603 | PASS on amortized time only

Eight paired workload orders in fresh processes. R602 lemmas excluded. Each order samples without replacement but samples overlap across seeds. Mean cumulative milliseconds include route construction and output collection with the graph already loaded.

| Queries | Shared | Compiled |
|---:|---:|---:|
| 1,024 | 5.99 | 56.35 |
| 8,192 | 41.00 | 65.52 |
| 32,768 | 153.38 | 93.15 |
| 65,536 | 329.47 | 124.43 |

At 65,536 queries compilation saved 205.03 ms [155.51, 254.56], a ratio of means of 2.65×. Setup alone averaged 54.55 ms for compilation. The observed change in preferred method falls between the two middle prefixes. No precise crossover inferred. Reverse traversal independently checked 524,288 paired outputs. Process peak RSS medians were 164,776 KiB shared and 166,946 KiB compiled. High-water marks include imports, extraction, parser and workload preparation. They do not isolate model size. Adding mean extraction and parsing changes totals to 1,194.65 and 982.90 ms respectively, about 1.22×. This excludes interpreter startup, download, hash check and test sampling. **The twofold result applies only to resident graphs**, with higher observed peak memory.

Both studies use Python integers and dictionaries, one pinned CPU and one lemma at a time, uncontrolled clock. See meta.json in each folder. R602 rows store seed, history cost, histogram and arm triples (tree, predictions, three timing vectors in ns for setup, first and full prefix). R603 rows store worker extraction and parsing ns, cumulative ns starting at setup, before/after process high-water KiB and ordered hex output bytes. Reports include minimum, median and maximum. R603 timings include chunk boundaries. All five targets are fixed. A changed target set requires rebuilding the flags.

## Reproduction

Use fresh result paths for collection. Replace new602 and new603 with r602 and r603 on check commands for archived replay. Keep the licensed database outside Git. The scripts check the pinned archive digest before reading.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
curl -fLsS https://wordnetcode.princeton.edu/3.0/WNdb-3.0.tar.gz -o /tmp/wn602.tar.gz
python scripts/r602.py results/new602 /tmp/wn602.tar.gz
python scripts/r602.py results/new602 /tmp/wn602.tar.gz check
python scripts/r603.py results/new603 /tmp/wn602.tar.gz
python scripts/r603.py results/new603 /tmp/wn602.tar.gz check
python scripts/check_r603.py results/new603 /tmp/wn602.tar.gz
```

Next compare compact flag storage and lazy memoization under target revisions. Retain shared traversal for occasional queries and changing targets until measured.
