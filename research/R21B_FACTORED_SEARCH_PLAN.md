# R21b: factored Table-3 search comparison

Status: **AMENDED CONFIRMATORY VARIANT; NOT_RUN.** R21 r1/r2 remain immutable failure/partial archives and are excluded. This design responds to a measured compute bottleneck in r2 (candidate-pair materialization reached 2,596,368 records in one graph and made the full registered grid infeasible). The amendment changes output representation, not the path recognizers, graph task, hypotheses, or decision threshold. Fresh seeds avoid reusing the nine viewed r2 instances.

## Lossless factored candidate contract

For each concept and each Table-3-compatible property pairing, retain sorted marker-ID sets for the two properties and the class label(s). Equal-property collisions denote all unordered pairs of distinct IDs from one set. Unequal-property collisions denote the Cartesian product with any shared marker ID excluded. Expanding a descriptor must recover exactly the explicit candidate set; candidate multiplicity is set-valued and one marker cannot collide with itself. If no candidates exist, no descriptor is emitted.

This is an output-representation optimization, not a new semantic rule. Before the timed study, an independent mechanics audit must compare expanded descriptors with direct pair enumeration on exhaustive small accepted-set fixtures, including empty/singleton sets, same-marker overlap, every Table-3 pairing, and duplicate IDs. Failure blocks the run.

## H/T/D/C/U

- **H:** On fresh generated graphs, the nine-state Figure-8 marker executor and a separate Table-2 regex-position BFS produce identical accepted `(marker, concept, property)` sets and identical lossless factored Table-3 descriptors. The complete route's latency difference remains empirical; neither executor is presumed faster.
- **T:** Use fresh base seeds `(1103, 1201, 1301, 1409, 1511, 1601, 1709, 1801, 1901, 2003)`, sizes `{200, 800}`, degrees `{2, 8, 32}`, and 40 marker origins (60 graph instances). Use the same source-derived witness construction as R21, one per marker and property assignments cycling over all five path classes; add the fixed-seed background links. Serialize every graph before evaluation. For each instance, collect ten alternating paired full-route repetitions including JSON read/parse, adjacency indexing, path recognition, accepted-record canonicalization, factored candidate construction and descriptor serialization. Save raw input hashes, per-instance outputs as canonical digests/counts, operation counts, timing components, p50/p95, throughput and complete environment. Bootstrap seed clusters at the 10 base seeds with 20,000 resamples and RNG seed `20261205`.
- **D:** Independent direct-regex replay must reproduce exact accepted-record count/hash and descriptor count/hash on every graph. Descriptor-expansion fixtures must exactly match naive explicit proposal sets. Report `PASS`, `FAIL`, `UNCERTAIN`, or `NOT_RUN`; any mismatch is FAIL. Decide latency using paired seed-cluster 95% CI of Q/M full-route median: M advantage only if the entire interval is above 1; Q advantage only if the entire interval is below 1; otherwise unresolved. Peak RSS is measured in separately launched method processes; if that capture fails, label memory `NOT_MEASURED` and do not infer an advantage.
- **C:** Compressing the output could remove unavoidable materialization work from the algorithmic comparison, but explicit consumers may still need the pairs. Descriptor cost and expansion cost will therefore be reported separately. Marker sharing may favor M, while Q can favor selective traversal. Backend, Python object layout, graph connectivity and synthetic witness density can dominate.
- **U:** Synthetic path graphs only; no KODIAK knowledge, agenda plausibility, antipromiscuity, parser/extractor, H1/H2/H3, energy, real text or historical hardware. This tests search substitution on a narrow source-derived mechanism and cannot diagnose why a historical architecture failed.

## Run controls and continuation

Freeze the fixture audit, fresh input generator, independent verifier and runner before any fresh graph is generated. Save outputs incrementally. Preserve all runner/verifier failures. Keep the full explicit-pair expansion outside the primary timed path; report its cost as a separate downstream diagnostic on a bounded fixture. Do not pool R21 r2 partial timings with R21b. If exact descriptor parity passes but no M/Q efficiency difference is resolved, proceed to a separately registered H1/H2 study; this diagnostic does not close the overall goal.

## Source

Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” *Cognitive Science* 13, 569–620. DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4). Table 2 p. 599, Table 3 p. 600, Figure 8 and §8.2 p. 601, conclusion §12 pp. 617–618. The descriptor is a project-defined lossless data structure for the Table-3 pair rules, not a mechanism attributed to Norvig.
