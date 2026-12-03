# R1 combined-vs-separate path automata audit (registered before run)

Status: **COMPLETED — SYNTHETIC MECHANICS PASS**. This is a synthetic mechanics/operation-count comparison of two exact recognizers for Norvig (1989) Table 2 path halves. It is not semantic inference, a full FAUSTUS reproduction, or an H1/H2/H3 test.

## Question

Does the nine-state combined Figure 8 DFA produce the same accepted `(marker, concept, path-property)` records and Table 3 candidate classes as running five disjoint path-specific DFAs, and what state-transition work differs on the same graph and marker origins?

Primary source: Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4), Table 2 (printed p. 599), Table 3 (p. 600), §8.2/Figure 8 (p. 601). Norvig says in §12 (pp. 617–618) that marker passing could be replaced by equivalent search; this comparison tests a specific finite-state encoding choice, not a uniquely necessary architecture.

## H/T/D/C/U

- **H:** Combined and disjoint per-property DFAs return identical accepted marker/property records and Table 3 candidate sets. The combined machine may reduce repeated prefix-state work because Ref, Elaboration, Constraint, and View share `I D*` structure; the experiment does not assume a reduction threshold.
- **T:** Build the same directed, typed synthetic graph and marker-origin set for both methods. Grid: 3 seeds × 2 node counts `{300,600}` × 2 base out-degrees `{4,12}` × 2 marker counts `{10,30}` = 24 graph instances. Cycle marker path properties across all five Table 2 classes; sample each `D*` repetition uniformly from `{0,1,2}`; route every planted witness to one shared hub, then add fixed-seed background edges. Run the combined Figure 8 DFA and five disjoint deterministic automata compiled from the Table 2 patterns. Use the same BFS scheduling and edge order. Compare accepted triples and unordered marker-pair/class suggestions. Record unique `(marker,node,state)` expansions, outgoing-edge transition attempts, accepted records, candidate count, and exploratory time.
- **D:** Mechanics PASS only if accepted triples and candidate sets match exactly on all 24 graphs. State/edge counts are descriptive with no pass threshold; no wall-time success criterion.
- **C:** Synthetic planted paths and a shared hub inflate collisions; random background edges may create extra paths. The combined machine shares some prefixes by design while the disjoint machines intentionally duplicate these states. This is an automaton-compilation comparison, not a comparison with optimized generic graph search or language models.
- **U:** Three graph seeds, small fixed grammar, no real semantic network, no parser or KODIAK, no antipromiscuity cutoff, no memory/energy measurement, no confidence interval. Output equivalence covers only accepted records/candidate classes, not complete inference meaning. Timing is uncontrolled Python wall time.

## Frozen construction and costs

For each graph, reserve unique source/intermediate nodes for each planted path and a shared hub; the tested node counts are large enough for all paths. Every path follows one Table 2 pattern with each `D*` expanded to 0–2 `D` edges. Background labels use the eight `(primitive, inverse)` link forms in Figure 8. Add background edges before the planted witnesses. Count base out-degree separately from witness edges; record total graph edges. Both methods receive the identical graph and origins. Candidate generation uses the same Table 3 grouping implementation after recognition. Report recognition costs separately from collision-pair checks and candidate output size.

Save per-instance metrics, checksums, code commit, environment, and a reproduction command. Any mismatch must retain a minimal counterexample; do not tune graph generation after seeing results.

## Archived result

Run: `results/faustus_representation_pilot/combined_dfa_audit_20261203/`; 24 graph instances across the registered grid. All accepted `(marker, concept, property)` sets and Table 3 candidate sets matched exactly. Combined-DFA state expansions were no greater than disjoint-DFA expansions in all 24 cases; median disjoint/combined ratios were 1.65× for state expansions, 1.67× for outgoing-edge transition attempts, and 1.81× for uncontrolled recognition wall time. At 600 nodes, base degree 12, and 30 markers, medians were 69,389 vs. 110,280 state expansions and 845,754 vs. 1,344,837 transition attempts; median candidate output was 859,081. The latter reflects dense random path ambiguity and no antipromiscuity cutoff, and dominates what is computationally meaningful about these workloads. The timing includes recognition only, not candidate generation, agenda evaluation, or representation construction. Exact equivalence and fewer automaton states are a narrow finite-state compilation result, not an H3 or end-to-end efficiency result.
