# R21: FAUSTUS marker passing versus equivalent graph search

Status: **PREREGISTERED DESIGN; NOT_RUN.** This is an execution-mechanism comparison, not a representation-learning experiment. It follows Norvig's explicit statement that marker passing was not essential to FAUSTUS if another search method finds the same inference types (§12, printed pp. 617–618).

## Prior comparator boundary

The repository already contains [R1_BFS_BASELINE_PLAN.md](R1_BFS_BASELINE_PLAN.md), [bfs_baseline_v2.py](../experiments/faustus_minimal/bfs_baseline_v2.py), and [its archived analysis](../results/faustus_representation_pilot/bfs_baseline_v2_20261203/README.md). That exploratory audit is limited to one Elaboration/Double-Elaboration path family and already-inspected generated examples; its bounded exhaustive walk is capped on some rows, timings were not measured, and its BFS uses a different selected path contract from the complete five-property recognizer. It cannot serve as an independent R21 confirmation or be pooled with R21.

## Rationale and scope

The existing Figure-8 recognizer and Table-3 proposer implement a finite subset of Norvig (1989). Prior synthetic work compared a combined DFA with disjoint DFAs, but did not compare marker propagation with a competent search implementation. The primary paper itself names breadth-first search (NEXUS) as an alternative. Therefore, counting a marker-passing win over a naive scan would not establish a distinctive architectural advantage.

R21 freezes one graph, marker-origin set, path grammar, and output contract, then compares two exact executors:

- **M (marker passing):** current nine-state transition table; propagate origin/concept/automaton-state/property states and record accepting properties.
- **Q (query-directed search):** launch one BFS per origin and use a separate, readable Table-2 pattern interpreter to control path extensions. Memoize the tuple (origin, concept, property, automaton state) so cyclic graphs terminate; emit the same origin/concept/property records.

Both methods use the same adjacency index, link direction representation, deterministic edge order, and collision grouping. The BFS control logic must not import the marker engine's transition table; otherwise the “alternative” would be only a scheduler rewrite. It may independently compile the Table-2 regular expressions and must pass exhaustive short-string agreement against those expressions before performance measurement. Neither method applies agenda plausibility, antipromiscuity, or learned extraction. The result is limited to path recognition and Table-3 candidate enumeration.

## Registered hypotheses and decisions

- **H:** For all generated instances, M and Q return identical accepted marker-origin/concept/property records and identical Table-3 candidate pairs. If outputs agree, the faster complete route is determined by paired timings over independently generated graph seeds; no a priori M advantage is assumed. Since these methods use the same fixed representation, this is neither H1 nor H2; comparison against F/G/D and a task-quality gate would still be needed for H3.
- **T:** Generate 100 graph instances using base seeds `(101, 211, 307, 401, 503, 601, 701, 809, 907, 1009)`, 2 graph sizes (200, 800) and 5 base out-degree levels (2, 4, 8, 16, 32). Each instance has 40 marker origins and includes source-derived planted witnesses covering all five Table-2 properties and six Table-3 pairings. Add fixed-seed random background links from the eight Figure-8 primitive/inverse forms. Reserve planted nodes so witnesses remain valid. Run M and Q on the exact same serialized graph. Save all accepted records, candidates, per-origin output counts, state expansions, edge-transition attempts, bytes read, build time, and latency for index build, recognition, collision grouping, and full route. Pair bootstrap seed clusters are the 10 base seeds; use 20,000 resamples and fixed bootstrap RNG seed `20261205`.
- **D:** Correctness gate passes only on exact output equality for every instance, independently replayed from serialized inputs. Report path-property coverage and operation counts per property; because M evaluates all five properties while per-origin Q can focus a requested property, primary timing compares both over the same required output set (all accepted properties and candidates), with a secondary property-specific diagnostic. Efficiency outcome is M_ADVANTAGE, Q_ADVANTAGE, or NO_RESOLVED_DIFFERENCE based on the seed-cluster paired 95% bootstrap CI of full-route latency ratio Q/M: M advantage if the entire CI is above 1; Q advantage if the entire CI is below 1; otherwise no resolved timing difference. Also report p50/p95, throughput, peak RSS by separately launched process, and output-sensitive cost. No H3 claim: this is a paired mechanism comparison on one synthetic path workload, not a competent contemporary ML baseline.
- **C:** A path-query planner may gain from sharing work across markers, while per-origin BFS can exploit query selectivity. Graph layout, runtime implementation, output density, adjacency indexing, and the chosen bounded grammar may dominate. Exact parity may also be due to both procedures implementing the same automaton rather than demonstrating semantic fidelity.
- **U:** Synthetic graphs only; no parser, KODIAK knowledge, semantic plausibility, agenda, learned representation, natural-text extraction, historical hardware, energy, or source-faithful benchmark. Timing is host/runtime-specific. This does not test H1/H2 or explain historical decline.

## Execution controls

1. Freeze code, seed list, serialization schema and verifier before measurement.
2. Generate and serialize all graphs before timing. Do not count random graph construction in the primary route; separately report it as workload preparation.
3. Include index creation from each saved graph in the complete route. Run each method in a fresh process to isolate peak RSS.
4. Alternate method order per seed. Warm-up is fixed at one untimed instance per graph-size/method; collect 10 timed repetitions per instance and report medians before cluster bootstrap.
5. The independent verifier must reconstruct expected accepted records from the saved edge list and a separate path interpreter, then recompute candidate pairings. Do not use the executor's internal transition helpers.
6. Preserve failures and raw traces in a new immutable result directory. Never overwrite a prior run.

## Historical interpretation boundary

Norvig's conclusion supports two limited observations: alternative search procedures were considered interchangeable when they found equivalent inference types, and representation/inference classes were shared design commitments. It does not identify a controlled historical failure cause. R21 tests only the paper-motivated computational substitution on a modern synthetic implementation. Even a clear M speedup would establish neither that marker passing was necessary nor that representation acquisition was the historical bottleneck.

## Sources

- Norvig, P. (1989), “Marker Passing as a Weak Method for Text Inferencing,” *Cognitive Science* 13, 569–620. DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4). Table 2 p. 599, Table 3 p. 600, Figure 8 and §8.2 p. 601, conclusion §12 pp. 617–618. Primary source PDF: https://www.norvig.com/marker-passing.pdf.
- Existing executable boundary: [R1 FAUSTUS implementation specification](R1_FAUSTUS_IMPLEMENTATION_SPEC.md).
- Prior finite-state compilation result: [combined DFA audit plan and report](R1_COMBINED_DFA_AUDIT_PLAN.md).

## Next action

Implement the second executor only after a code-level equivalence review of the current nine-state transition table. Run mechanics fixtures first, then freeze the runner/verifier and collect the registered workload. If the code cannot produce the stated exact output contract without inventing source-underspecified semantics, narrow the comparison to accepted path properties and keep agenda semantics out of scope; record that amendment before any timing run.
