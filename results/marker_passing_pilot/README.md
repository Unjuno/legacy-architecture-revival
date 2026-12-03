# Marker passing synthetic pilot (2026-12-03)

Status: exploratory mechanics check; **NOT_CONFIRMATORY**. Synthetic data only. This is not a reproduction of FAUSTUS, not a comparative architecture result, and not evidence about historical failure causes.

## Question and criteria

**H (narrow pilot):** On generated labeled graphs with guaranteed three-edge paths, marker-state traversal can retrieve each path. **T:** 3 generator seeds, 100 queries per seed, two exact graph traversal formulations. **D:** report exact-match accuracy and traversal work; no superiority threshold was preregistered because the two formulations are not distinct historical architectures. **C:** the generator inserts a query-specific relation label for every hop, making the task mechanically easy and ensuring every query is positive. **U:** only 300 synthetic queries, three seeds, no negative/ambiguous cases, and uncontrolled Python wall-clock timing.

## Results

| Method | Accuracy | Median edge examinations | Median latency (ns) |
|---|---:|---:|---:|
| Marker-state BFS | 1.000 | 17 | 1,753 |
| Layered BFS | 1.000 | 17 | 1,201.5 |

Both methods return the guaranteed path in all 300 cases and examine the same median number of edges. The observed timing difference is not interpretable as an architecture advantage: these are two Python formulations of the same labeled-path traversal and timing was not controlled. The pilot does not evaluate a FAUSTUS path-shape recognizer, KODIAK representation, inference agenda, learned knowledge extraction, an encoder, or an end-to-end deployment path. It therefore cannot assess H1/H2/H3.

## Reproduction

From repository root:

```bash
python experiments/marker_passing_pilot/run_pilot.py --out results/marker_passing_pilot/reproduction --seeds 17 29 43
```

The output path must not already exist. Pure Python; no third-party dependencies. Raw per-query records, summary, and run manifest are preserved under `run_20261203/`. Hardware and OS were not captured in the first run, so latency is retained only as raw exploratory measurement and should not be compared across machines.

## Structured shared-relation pilot (separate run)

A follow-up pilot removes the earlier per-query relation labels and positive-only design. Run `structured_20261203/` uses a shared relation vocabulary `{0,1,2,3}`, a fixed query sequence `[0,1,2]`, and 120-node directed graphs. Each seed has 40 positive source-target pairs with an inserted witness and 40 negative pairs labeled by an independent recursive exact-path reference implementation. Marker-state propagation carries `(node, pattern-position)` states and merges duplicates. This remains a small synthetic mechanics test, **not** a faithful FAUSTUS implementation or a comparison against a learned model.

Across seeds 101, 202, and 303 (240 queries): positive accuracy 1.000 (120/120), negative accuracy 1.000 (120/120), overall 1.000 (240/240). Median edge checks were 52.5 for positives and 29.5 for negatives. Median wall-clock times were 5,708.5 ns and 3,345 ns respectively; these uncontrolled single-process values are descriptive only. This does not demonstrate H1, H2, or H3. The pattern and path length are fixed, and no held-out real data, ambiguity in query parsing, language encoder, resource-matched model baseline, confidence interval, or controlled performance benchmark is included.

Reproduce with:

```bash
python experiments/marker_passing_pilot/run_structured.py --out results/marker_passing_pilot/reproduction --seeds 101 202 303
```

## Graph-size/branching/path-length diagnostic

`scaling_20261203/` evaluates state propagation on random synthetic graphs at 80/160 nodes, out-degree 2/6, and fixed relation-sequence lengths 2/4/6. Each cell has 60 queries over three seeds. Gold labels come from an exact recursive enumerator; the marker-state implementation is checked for agreement. All cells had 100% agreement (720/720). In degree-2 cells, the sampled query sets contained zero reachable positives, so those accuracy values are not evidence of positive retrieval. At degree 6, positive fractions varied from 1.7% to 15%, illustrating the low and uneven positive prevalence. Median edge checks increased with pattern length at degree 6 (e.g. 12, 45, 99 at 80 nodes), while node-count doubling had modest effect in this limited grid. These are task-complexity diagnostics, not architecture comparisons; relation vocabulary is random and timing is uncontrolled. No claim of scaling advantage is made.

## Balanced stratified scaling follow-up

To address the low positive prevalence in the prior scaling diagnostic, `stratified_scaling_20261203/` inserts 20 positive witness queries and samples 20 negative queries per seed and parameter cell (3 seeds × 12 cells = 1,440 queries). Negative pairs are included only after the exact recursive oracle confirms no matching path. Each cell therefore contains 60 positives and 60 negatives. Across all cells, marker-state propagation agreed with the oracle on 1,440/1,440 queries. Median edge checks rose with path length and branching; for example at 80 nodes, out-degree 2 gives 6/16/30 checks for lengths 2/4/6, while out-degree 6 gives 15/36/77.5. Doubling node count does not show a consistent monotonic change in this small sample. These figures describe this synthetic generator and query distribution only. The oracle and propagation solve the same exact problem, so this is correctness and workload characterization, not architecture evidence. Timing remains uncontrolled.

## State merging versus exhaustive path enumeration

`traversal_compare_20261203/` compares two exact procedures on matched balanced synthetic queries: (1) recursive DFS that exhaustively enumerates all paths matching a fixed relation pattern, and (2) marker-state traversal that merges duplicate `(node, pattern-position)` states and stops after finding a witness. Grid: 40/80 nodes, out-degree 3/6, path lengths 3/5/7, three seeds, 10 positive and 10 reference-verified negative queries per seed/cell (720 unique queries; each processed by both methods, 1,440 method records). Both methods were correct on every query.

At 80 nodes and out-degree 6, median edge checks for DFS vs state merging were 43 vs 22 (length 3), 163.5 vs 38 (length 5), and 673.5 vs 77 (length 7). At length 7 median Python latency was 43,499.5 ns vs 7,496.5 ns in this run. These results demonstrate the benefit of state deduplication and early witness termination relative to a deliberately exhaustive DFS baseline on this synthetic task. They do **not** establish a benefit over optimized graph search, FAUSTUS, or a modern lightweight ML system. The DFS is not an optimized baseline, timings are uncontrolled, and synthetic relation patterns do not model natural-language inference.

## Stronger traversal baselines: FIFO BFS and LIFO propagation

`search_baselines_20261203/` reuses the balanced synthetic grid and compares exhaustive recursive DFS, FIFO layered BFS with visited-state merging and early exit, and LIFO state propagation with the same state-merging rule and early exit. All three were correct on all 720 matched queries (2,160 method records). For 80 nodes, out-degree 6, pattern length 7, median edge checks were 673.5 (exhaustive DFS), 479.5 (FIFO BFS), and 77 (LIFO). Median times were 43,970 ns, 46,639 ns, and 7,866.5 ns respectively in this uncontrolled run.

This comparison shows strong sensitivity to algorithm design and traversal order on the chosen generator. FIFO is a more relevant baseline than exhaustive DFS and substantially narrows the apparent operation-count gap. LIFO's favorable result may depend on edge insertion order and witness placement; queue discipline and neighbor ordering were not randomized independently. FIFO and LIFO are the same basic visited-state graph search with different scheduling, not separate historical architectures. Do not interpret these synthetic Python numbers as a FAUSTUS or real-world advantage.

## Neighbor-order sensitivity

`order_sensitivity_20261203/` repeats each of 720 matched synthetic query identities with 10 independently shuffled neighbor orders and compares FIFO vs LIFO visited-state traversal (14,400 method records). Both retained 100% accuracy. At 80 nodes/out-degree 6, median edge checks for FIFO vs LIFO were 42 vs 33 (length 3), 137.5 vs 79 (length 5), and 479.5 vs 223.5 (length 7). At length 7 the 10th–90th percentile edge-check range was 6–994 for FIFO and 6–582 for LIFO. Thus order changes the workload substantially; LIFO's lower median persisted across these sampled permutations but with wide variation. The query graph still has inserted witnesses and generator-selected negatives, and only this fixed synthetic task is covered. No inference to real-world reasoning or FAUSTUS is warranted.

## Record-count audit correction

The initial prose reported 1,080 unique queries for `traversal_compare_20261203/`, `search_baselines_20261203/`, and the base query identities in `order_sensitivity_20261203/`. This was an arithmetic error: the grid has 2 node counts × 2 degree values × 3 path lengths × 3 seeds × 20 queries = 720 unique queries. The archive contains 1,440, 2,160, and 14,400 method/order records respectively. `python scripts/verify_marker_passing_archive.py` now checks these counts, paired methods, exact prediction correctness, and run checksums directly from the saved files. This correction changes the reported denominator only; archived predictions and per-cell metrics are unchanged.

The archive verifier also regenerates query graphs and query order from seeds for the two registered search-audit runs (`search_baseline_audit_20261203/` and `search_cost_audit_20261203/`). It checks saved source/target/pattern/gold fields against that regeneration and re-evaluates every label using an independent layer-set oracle. Positive witnesses are inserted before negatives are sampled; saved negatives remain negative on the final graph. This rules out the suspected late-positive contamination in these two runs. Other older pilot runs are checked for checksums/counts/predictions but are not all regenerated by this helper.

## Stronger search baseline audit

`search_baseline_audit_20261203/` is the run for the independently committed protocol in `research/R1_SEARCH_BASELINE_AUDIT_PLAN.md`. It evaluates 720 unique queries (3 seeds × 12 cells × 20 balanced queries) with exhaustive recursive DFS, deque FIFO state search, LIFO state search, layer-set adjacency scans, and layer-set dynamic programming with a per-node/per-label index. All 3,600 method-query records match the reference labels. The pre-index graph has 290 median edges; the per-node/per-label index build took a median 75,522 ns across graph configurations. Index build is excluded from per-query latency and reported separately.

At 80 nodes and base out-degree 6, median edge visits for path lengths 3/5/7 were 22/42.5/129 for LIFO and 10.5/36.5/133 for indexed layer sets. The indexed method visits only edges matching the current relation label, while other methods count each adjacency record they inspect, so these counts are not identical work units. At length 7, median query latency was 12,057.5 ns for LIFO and 12,393.5 ns for indexed layer sets, with the index construction overhead excluded. Timing is uncontrolled Python and does not imply an architecture advantage. This stronger baseline audit narrows the earlier scheduling result: at this grid point, indexed layer DP is close to LIFO in both operation count and measured query time, while storing additional index state. No result establishes H3 or a FAUSTUS advantage.

Reproduce from the repository root with:

```bash
python experiments/marker_passing_pilot/run_search_baseline_audit.py --out results/marker_passing_pilot/reproduction_search_audit
python scripts/verify_marker_passing_archive.py
```

### Cost-accounting rerun

The first search-baseline archive is retained, but audit found its FIFO/LIFO `peak_frontier` values were always zero and its `work_items` field combined non-equivalent counters. The separately registered `search_cost_audit_20261203/` rerun corrects this: 720 queries × five methods (3,600 rows) again matched all labels; it records queue/layer-set peak sizes and labels the expansion counter per method. It also repeats index construction 10 times per graph and estimates nested Python object sizes.

At 80 nodes/base degree 6/path length 7, corrected medians are 632.5/496.5/129/496.5/133 edge visits for exhaustive DFS/deque FIFO/LIFO/layer scan/indexed layer sets, with median state expansions 172/102.5/26.5/70/70. Median peak pending states are not defined for recursive DFS; for the remaining methods they are 37.5/11/37/37. Median query times in this run were 43,555/52,834/16,099/23,651/13,055 ns. These are uncontrolled Python timings, and index query time excludes construction.

Across the 36 graph configurations, median graph footprint was approximately 25,972 bytes, standalone index footprint 31,788 bytes, combined graph+index footprint 56,080 bytes, and incremental index footprint 30,108 bytes. These values use recursive `sys.getsizeof` with shared object identities counted once; they are Python implementation estimates, not portable memory measurements. Ten index-build repetitions per configuration yielded a median of configuration medians of 19,897.5 ns (range 10,115–34,737 ns), lower than the single-build median in the first run. The first build figure remains archived as a noisy one-shot measurement. Cost-inclusive results weaken any claim of a distinct LIFO advantage: indexed layer sets have similar edge visits and somewhat lower observed query time at this cell while adding roughly 30 KB of index structure. No architecture-level conclusion follows.

## Archive integrity audit

On 2026-12-03, the HDC archive verifier passed (21 rows, 3 seeds, 450 test examples, 9,450 predictions). The marker-passing run checksum files initially included self-referential entries and repository-root-relative paths despite run-local verification instructions. This was a checksum-manifest defect, not a data mismatch. All marker-passing SHA256SUMS files have been regenerated from within each run directory, cover only `manifest.json`, `metrics.json`, and `summary.json`, and verify successfully with `(cd results/marker_passing_pilot/<run> && sha256sum -c SHA256SUMS)`. The first run created before `metrics.json` began listing `SHA256SUMS` as its own hash; the manifest now excludes itself.
