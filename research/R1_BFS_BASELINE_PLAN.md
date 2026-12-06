# R1 secondary search-baseline audit

Status: **exploratory secondary analysis; protocol to be frozen before computing any search-baseline outputs** (2026-12-03). The underlying graph set and marker-passing results are already public; this is not a blind or independent confirmation.

## H/T/D/C/U

- **H:** On identical archived directed graphs, a bounded exhaustive path enumerator, a Table-2-pattern-pruned BFS, and the combined Figure-8 marker engine produce the same Double-Elaboration target candidates. Their graph-search work counts may differ; no runtime or architecture-efficiency advantage is hypothesized by this analysis.
- **T:** Read only the 1,620 graph records in `results/faustus_representation_pilot/relation_task_v2_20261203/metrics.json` (SHA-256 `b912ac81a7cfbf82dd6674cf9b5f76111c51955ae90303104e7069891da86f10`), pair oracle/degraded rows by `(seed, example_index)`, and process all records. For each of the two marker origins, recover endpoints accepted by the Table-2 Elaboration language `I D* S C D*` using three methods:
  1. **Exhaustive bounded path enumeration:** enumerate every directed walk from the origin, independent of edge label, through maximum length `4|V|-1`; apply an independent path-string matcher to each prefix. `V` is the number of distinct graph vertices in the archived edge list. A deterministic cap of 10,000 expanded path prefixes per graph/origin prevents runaway work. If the cap is reached before completion, mark that origin `CAPPED`, preserve lower-bound work counts, and make no exactness or accuracy claim for the exhaustive method on that graph. No cap increase is allowed after inspecting outcomes.
  2. **Pattern-pruned BFS:** traverse product states `(vertex, regex state)` for the path-specific four-state recognizer of `I D* S C D*`; queue only transitions accepted by that pattern automaton. Count unique state expansions and outgoing edge transition attempts.
  3. **Marker passing:** run `propagate_with_stats` on both origins with the combined Figure-8 recognizer, then select accepted `Elaboration` endpoints and apply the existing Table-3 proposer. Record state expansions and edge transition attempts. This engine covers five path properties while the first two methods target Elaboration only, so operation counts are descriptive and not directly scope-normalized.

  For each method, intersect endpoint sets of the two origins to form Double-Elaboration candidate concepts and compare the designated target boolean and complete shared-endpoint set. Also verify the marker method's target boolean against the already archived prediction. Preserve per-graph/per-method work counts and cap status. No graph or label is regenerated, and no model is fitted.
- **D:** Exactness PASS for an algorithm pair only if endpoint and target candidate sets match on every processed archived graph; any mismatch is FAIL with the counterexample retained. If exhaustive enumeration is capped on any graph, its dataset-wide exactness status is UNCERTAIN and only completed/censored work counts are reported. BFS-versus-marker exactness can still PASS independently. No operation-count threshold, timing, or speed claim is part of the decision rule.
- **C:** The graph generator is intentionally aligned with the Elaboration regular language; the raw data contains small graphs and only two negative types. The path-specific BFS receives supplied marker origins and a target, while marker passing runs a broader five-property recognizer. The exhaustive path bound relies on the finite four-state product graph; implementation mistakes in the bound or matcher could affect parity.
- **U:** This is a secondary analysis of one already-seen synthetic dataset, not a new confirmatory study. It does not test language input, learned extraction, complete FAUSTUS/KODIAK semantics, generic graph-reasoning performance, or end-to-end resource cost. Expansion counts are algorithmic bookkeeping, not wall-clock speed, memory, or energy.

## Fixed inputs and reproduction

- Dataset commit: `6d87300228568a9f7590a57fb8cecf4bd102e984`.
- Dataset and manifest hashes: metrics hash above; manifest SHA-256 `32a4f39f45b17012bbb12f4a6790da7b73fcbd20661c10d1b01a10b070ea28af`.
- Fixed input records: all 810 oracle graphs and 810 degraded graphs; no subsampling.
- Search cap: 10,000 expanded path prefixes per graph/origin for exhaustive enumeration only.
- Planned output: `results/faustus_representation_pilot/bfs_baseline_v2_20261203/` with raw per-graph methods/work/candidates, summary, manifest, and checksums. Output path must not already exist.
- The experiment command and exact implementation hash will be recorded in the manifest before result publication.

