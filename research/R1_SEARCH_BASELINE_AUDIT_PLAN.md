# R1 search baseline audit (registered before run)

Status: **COMPLETED — EXPLORATORY**. The protocol was committed before execution. This is an algorithmic baseline audit on a synthetic fixed-label reachability task, not a FAUSTUS reproduction or confirmatory H3 test.

## Question and scope

Do the previously observed state-merged traversal operation counts remain favorable when compared with a deque-backed FIFO implementation and straightforward layer-set dynamic programming, including a graph label index? The task is exact reachability for a fixed relation-label sequence. This audit tests implementation baselines and workload accounting only.

## H/T/D/C/U

- **H:** On the frozen synthetic query graphs, all exact methods return the same answers; their edge-scan counts vary by scheduling and indexing. The experiment makes no directional superiority claim.
- **T:** Generate 3 seeds × 12 graph configurations × 20 balanced queries = 720 query identities. Run five methods on each graph/query: exhaustive recursive path DFS; deque FIFO over `(node, position)` with state deduplication and early target exit; LIFO stack over the same states; layer-set DP scanning outgoing adjacency; layer-set DP using a prebuilt per-node/per-label adjacency index. Generate 10 witness positives and 10 oracle-verified negatives per seed/configuration. Compare exact predictions paired by query.
- **D:** A mechanics pass requires all five methods to match the reference labels on all queries and all outputs to be retained. Operation counts are descriptive; no method wins on timing based on this run. Timing and preprocessing/index costs are reported separately.
- **C:** Synthetic fixed-length sequences and inserted witness paths favor the task structure; the indexed method incurs preprocessing/storage omitted from per-query scan counts; source insertion order, graph density, and negative sampling affect search work. Exhaustive DFS can be intentionally expensive. Python container/backend costs are not architecture-level evidence.
- **U:** Only three graph seeds and 720 query identities; no independent real data, learned representation, natural-language parsing, KODIAK semantic network, confidence interval, or hardware-controlled latency. Methods share one problem definition but differ in scheduling/data representation.

## Frozen protocol

- Seeds: 131, 149, 167.
- Grid: nodes `{40,80}` × base out-degree `{3,6}` × relation-sequence length `{3,5,7}`.
- Relation sequence: `((i * 3 + 1) mod 4)` for positions `i=0..L-1`.
- Each seed/configuration starts with independent random labeled directed edges. Insert 10 positive witness paths, then select 10 negative source/target pairs only when recursive exact DFS finds no path. Evaluate all 20 against the final graph.
- No tuning, seed replacement, or result-based parameter changes. Use one fixed graph per seed/configuration across methods. Each method sees the same query order and edge ordering.
- Record per-query answer, edge records scanned, states/frontier sizes or recursive calls, wall-clock nanoseconds, and label-index build time/entry count. Keep build time outside query timing and report it explicitly; report it alongside, not hidden from, the indexed method's deployment cost.
- Aggregate by method/configuration. Preserve all raw query records and environment manifest. Do not infer architecture-specific speed from Python timings.

## Interpretation boundary

An exactness pass validates implementation agreement for this task only. A reduction in edge scans versus exhaustive DFS demonstrates state reuse relative to path enumeration; a result against FIFO, layer-set DP, or indexed adjacency is a stronger baseline audit but still does not establish H3 or compare with contemporary ML systems. Results must be labeled exploratory.

## Archived result

Run: `results/marker_passing_pilot/search_baseline_audit_20261203/`; seeds 131/149/167; 720 queries and 3,600 method records. All methods matched all query labels. At 80 nodes/base degree 6/path length 7, median edge visits were 632.5 (exhaustive DFS), 496.5 (deque FIFO), 129 (LIFO merged states), 496.5 (layer-set scan), and 133 (label-indexed layer sets). Median query times were 38,166.5, 43,969.5, 12,057.5, 22,573.5, and 12,393.5 ns respectively. The label index's median build time across all graph configurations was 75,522 ns (median 290 graph edges). Query time excludes index construction; timing is uncontrolled. For indexed search, `edge_visits` counts only label-matched adjacency entries, unlike the full-adjacency scan count used by other methods. The close LIFO/indexed result limits a distinctive scheduling claim; it does not establish a speed or resource advantage over contemporary systems.

## Measurement audit addendum (registered before rerun)

Inspection of the first archive found that `peak_frontier` was recorded as zero for queue methods and that the generic `work_items` field mixed recursive calls, queue pops, and final-layer cardinality. These columns are not valid cross-method memory/work comparisons. Preserve the first run unchanged. A separate audit rerun will record actual maximum pending queue size for FIFO/LIFO, maximum layer-set size for DP, recursive calls for DFS, and a method-specific `state_expansions` definition (recursive calls; deque/stack pops; sum of layer frontier sizes). It will estimate Python object footprint of the graph, index, and combined graph+index via recursive `sys.getsizeof`, accounting for shared object identities, and repeat index builds 10 times per configuration to report a median. These are implementation diagnostics, not portable architecture memory measurements. The rerun must not use the first result to change seeds, graph parameters, or task; all earlier H/T/D/C/U decisions remain in force.

Cost rerun completed at `results/marker_passing_pilot/search_cost_audit_20261203/` with the same 720 queries and five methods; all 3,600 rows match their labels. The corrected run reports true maximum frontier sizes and method-specific state expansions. At 80 nodes/base degree 6/path length 7 the median peak frontier is 37.5 for deque FIFO, 11 for LIFO, and 37 for both layer-set methods; DFS has no frontier metric. The graph/index standalone/combined/incremental Python object-size medians are 25,972/31,788/56,080/30,108 bytes. Repeated index-build time median across configurations is 19,897.5 ns (range 10,115–34,737 ns). These metrics remain implementation-specific. The one-shot first-run build time (75,522 ns median) is retained and should be treated as noisy; the cost rerun's repeat-build result is preferred descriptively.

An archive verifier now reconstructs the seeded graphs and query sequence for both search-audit runs, checks every saved source/target/pattern/gold field, and validates labels with a separate layer-set oracle. It confirms all positives are inserted before negative sampling and that sampled negatives remain negative in the final graph. This closes the specific query-label contamination concern for these runs; older exploratory archives have not all received the same full regeneration check.
