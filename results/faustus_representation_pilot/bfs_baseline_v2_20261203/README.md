# R1 secondary graph-search audit

Status: **EXPLORATORY SECONDARY ANALYSIS**. The underlying synthetic graphs and marker predictions had already been evaluated and published; this is not an independent or blind confirmation.

## Protocol and reproduction

The analysis follows [R1 BFS baseline plan](../../../research/R1_BFS_BASELINE_PLAN.md), frozen before any search-baseline outputs in commit `3118e83c10d597071689fe4112acb0adfe48fde1`. It processes all 1,620 archived graph records (810 oracle and 810 degraded), input SHA-256 `b912ac81a7cfbf82dd6674cf9b5f76111c51955ae90303104e7069891da86f10`.

Reproduce from repository root:

```bash
python experiments/faustus_minimal/bfs_baseline_v2.py --out results/faustus_representation_pilot/bfs_baseline_v2_reproduction
```

The output directory must not already exist. Python 3.12.14; the code uses the Python standard library and repository marker-passing implementation.

## Methods and comparison boundary

For each graph and each of two supplied marker origins, the methods find endpoints matching Table-2 Elaboration path language `I D* S C D*`:

1. **Exhaustive bounded walk enumeration:** visit graph walks without link-type pruning up to `4|V|-1` edges, applying a separate path-string matcher to each prefix. Cap: 10,000 expanded prefixes per graph/origin.
2. **Pattern-pruned BFS:** search the product of graph vertices and a four-state `I D* S C D*` recognizer.
3. **Marker passing:** run the combined Figure-8 recognizer and Table-3 proposer, then compare only Elaboration endpoints and Double-Elaboration intersections.

The first two methods are specialized for Elaboration. Marker passing processes five Table-2 properties. Therefore their operation counts have different scopes; they are descriptive counts, not normalized measures of speed or algorithmic efficiency. No wall-time, throughput, memory, or power measurement was made.

Historical motivation: Norvig (1989), §12, printed pp. 617–618, notes NEXUS used breadth-first search for similar connections and says another search method could substitute if it found equivalent inference types. This audit examines candidate-set equivalence for one narrow Table-3 class; it does not test equivalence across FAUSTUS's full inference classes. DOI: [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4).

## Results

| Method | Graph records with complete result | Target accuracy on completed records | Candidate set matches marker |
|---|---:|---:|---:|
| Exhaustive bounded walks | 1,612/1,620; 8 hit cap | 83.9% on completed records only | 1,612/1,612 completed |
| Pattern-pruned BFS | 1,620/1,620 | 83.7% | 1,620/1,620 |
| Marker passing | 1,620/1,620 | 83.7% | Reference |

The 83.7% aggregate for BFS/marker combines the previously measured oracle and degraded records: oracle rows are 100% accurate and degraded rows 67.4%. The exhaustive accuracy is conditional on uncapped records and is not directly comparable as a complete-dataset metric.

Pattern-pruned BFS returned exactly the same shared Elaboration endpoint sets and target decisions as marker passing on every archived graph. Exhaustive walk enumeration matched the marker endpoint sets on every completed record; eight records reached the registered prefix cap, so dataset-wide exhaustive parity is **UNCERTAIN**. No cap was changed and no examples were substituted.

Descriptive work counts per graph record:

| Method | Records | State/path-prefix expansions, mean / median / max | Edge attempts/extensions, mean / median / max |
|---|---:|---:|---:|
| Exhaustive bounded walks | 1,612 completed | 26.70 / 14 / 8,636 | 24.70 / 12 / 8,634 |
| Pattern-pruned BFS | 1,620 | 8.23 / 8 / 16 | 8.80 / 9 / 16 |
| Marker passing | 1,620 | 8.29 / 8 / 16 | 8.84 / 9 / 16 |

These counts support candidate-set equivalence and show how the fixed enumerator visits more path prefixes than the fixed regex BFS on completed records. The scope mismatch with the five-property marker engine, small synthetic graphs, and lack of hardware timing prevent an architecture-efficiency or deployment-speed conclusion. The result does not test H1 learned-representation benefit, H2, H3, real data, or historical failure causes.

## H/T/D/C/U

- **H:** Equivalent candidate sets for exhaustive bounded search, pattern-pruned BFS, and marker passing on the same archived graph inputs.
- **T:** All 1,620 raw graph records; two marker origins; endpoints and target candidates compared; search expansions and edge attempts recorded.
- **D:** BFS versus marker exactness PASS (all 1,620). Exhaustive versus marker exactness UNCERTAIN (eight capped records; 1,612 completed agree).
- **C:** Generator is aligned with the tested regex; graph/task sizes are small; specialized BFS and five-property marker passing do different amounts of work; raw labels were already inspected.
- **U:** Secondary synthetic analysis only. Work counts are not time or memory. It tests one Table-3 class and no learned representation or text input.

Raw method records, per-origin endpoints/work, summary, environment, input hash, code hash, and archive checksums are included in this directory.

