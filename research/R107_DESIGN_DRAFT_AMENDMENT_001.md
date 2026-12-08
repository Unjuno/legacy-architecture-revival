# R107 design draft amendment 001: decision direction and confirmatory units

Status: **design amendment; not preregistered; no graph or label generation**. It supersedes inconsistent or underspecified portions of the initial R107 draft before any data exist. [Amendment 002](R107_DESIGN_DRAFT_AMENDMENT_002.md) later specifies deterministic streams, query IDs, isomorphism, timing workers, and bootstrap mechanics. The prior draft and preflight remain in history. This amendment contains design decisions, not experimental results.

## 1. Correct the primary speedup direction

The initial draft says “GNN/marker throughput ≥2×,” which would reward a faster GNN and point opposite to the project's H3 objective. This was a design error found before data generation.

The registered speedup must be stated as:

`marker speedup = marker throughput / GNN throughput = GNN full-route wall time / marker full-route wall time`.

The primary Q=256 decision passes only if the 95% lower confidence bound for that ratio is at least 2.0. Include graph input parsing, relation-channel/feature construction, marker recognition or GNN graph encoding, the 256 query answers and output serialization in both routes. Use independent complete-route calls for Q=256. Measure Q=1/16/64 under the same independent boundary as secondary workloads. If queries share an encoded graph, report the resulting marginal query throughput separately; do not substitute it for the primary complete-route ratio.

This corrects the decision direction. It is not a speed result. The earlier arithmetic count of 80,000 graph encodings assumes independent complete-route calls for all four Q values, ten repetitions, 500 graphs, one marker route and three GNN seeds. The Q=256 primary alone contributes 20,000 of those calls. If an implementation reuses setup across Q, count and report that as a separate amortized workload.

## 2. Confirmatory graph and model units

Keep 500 graphs per split but divide them into **20 independently seeded graph clusters ×25 graphs per cluster**, rather than five clusters ×100 graphs. Candidate nonoverlapping root-seed ranges are fit `107011–107030`, dev `107101–107120`, and confirmation `107201–107220`. Freeze exact per-graph stream derivation before implementation. This increases the number of independent generation clusters without increasing graph or query count.

Retain model seeds `{17,29,43}` for the draft budget. Do not bootstrap over only three model seeds to imply a well-estimated population of training runs. Instead report all three seeds individually. For each seed, calculate paired quality confidence intervals by resampling the 20 graph clusters, then graphs within selected clusters, with the same sampled graphs for marker and GNN. A registered bootstrap should resample complete graph records and recompute pooled query metrics; never resample query rows as if they were independent.

For each of the three model seeds, require both exact six-bit query accuracy and six-class macro-F1 difference (`marker − GNN`) to have a 95% lower bound greater than −1 percentage point. For each seed separately, require dev macro-F1 ≥0.95 and dev recall ≥0.90 for every class. Report cross-seed spread descriptively; no confidence interval over the 3-seed population is claimed. The primary speedup gate also applies per GNN seed: the cluster-bootstrap lower bound of marker/GNN speedup at Q=256 must be ≥2.0 for all three. This is conservative but aligns the claim with the actual trained seeds.

The total remains 500 graphs and 528,000 queries per split. The static parameter/MAC estimate remains unchanged because it depends on total graphs and the three model seeds, not the number of clusters.

## 3. Generator and interface clarifications

- The current primary data design does **not** prescribe manually constructed hard-near-miss graph records. Random distractor facts are sampled under the fixed degree stratum. Wrong-label, wrong-direction, wrong-endpoint, and wrong-marker cases belong in hand-calculated mechanics fixtures only unless a later pre-data amendment specifies their count, insertion order, and contribution to exact edge totals.
- All routes receive the same primitive facts projected into twelve relation channels (six labels, forward/inverse). The marker automaton matches eight of those channel types and ignores four; the GNN may use any supplied relation channel. This is an executor-capacity difference, not a route-input difference.
- The serving input includes candidate query IDs (unordered marker pair and candidate target) but no candidate-target-role node feature and no gold sidecar. The scorer alone reads the six-bit gold vectors. Freeze the canonical query serialization and hash procedure used for timing subsets and fit negative selection before generation.
- A duplicate graph means equality up to a directed, edge-labeled graph isomorphism preserving the origin-node set and candidate-target set as separate colors; marker references and query tuples must be transported through the same isomorphism. Specify whether marker identities are fixed or may permute consistently; the auditor must use the same rule across splits.

## 4. Primary-source bindings

The existing source-to-implementation crosswalk identifies Norvig (1989), *Cognitive Science* 13(4), DOI `10.1207/s15516709cog1304_4`: Table 1, printed p. 595 (link notation); Table 2, printed p. 599 (typed path halves); Table 3, printed p. 600 (collision classes); Figure 8 and §8.2, printed p. 601 (combined recognizer and collision procedure). These references support the proposed partial task definition only. They do not establish full KODIAK semantics or historical failure causes.

## 5. Updated H / T / D / C / U

- **H:** For each of three frozen GNN seeds, the partial marker executor is noninferior within 1 pp on exact six-bit accuracy and macro-F1 on the 1,056-query graph universe; marker/GNN complete-route throughput at Q=256 has a 95% cluster-bootstrap lower bound ≥2.0; marker peak RSS is no higher than that seed's GNN route.
- **T:** Use the canonical contract in the format/resource preflight; 20 clusters ×25 graphs per split; five witness pairings; independent regex-position BFS plus direct Table-3 expansion; three fixed GNN seeds; all queries for correctness; independent complete-route timing for each Q. No generated data until exact source/code review, the measured shape-only resource check, and a clean preregistration.
- **D:** Marker and oracle outputs agree exactly on every query/class. Each seed passes GNN dev adequacy. For each seed, both paired quality lower bounds exceed −1 pp; each seed's Q=256 marker/GNN throughput-ratio lower bound is ≥2; and marker RSS ≤ GNN RSS. Any failed adequacy is `NOT_RUN_INADEQUATE_BASELINE`; any unresolved interval is `UNCERTAIN`; no threshold changes after confirmation.
- **C:** Synthetic planted paths may favor symbolic recognition; the GNN sees the same graph and can exploit relation channels ignored by the partial automaton. Three trained seeds do not characterize all training variability. Results are limited to this supplied-graph interface and hardware/backend.
- **U:** No experiment has run. This cannot establish H1, H2, full FAUSTUS, natural-language acquisition, general architecture superiority, or historical causation.

## Remaining preregistration gates

Freeze the query hash/serialization, exact graph RNG derivation, cluster identity and isomorphism transport, bootstrap RNG/aggregation, class-threshold operation, request timing and process-memory boundary, allowed compute budget, and source/code hashes. The 80,000-call estimate is a design workload, not measured feasibility. Obtain independent review of the exact generator/oracle code commit before any graph generation. Keep status **NOT_PREREGISTERED** until every gate clears.
