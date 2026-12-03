# R1 synthetic relation-composition study plan (v2)

Status: **v2 protocol frozen before evaluation; EXECUTED**. Protocol content is preserved from commit `82dd595361cb70c3a10cabc1108f0f8d71308720`; this status banner was clarified after execution to distinguish it from the superseded v1 draft. See the [v2 result](../results/faustus_representation_pilot/relation_task_v2_20261203/README.md) and [current R1 status](STATUS.md).

## Purpose and evidence boundary

This is an independently authored synthetic task to test structural reasoning mechanics while a redistribution-compatible real corpus is unavailable. It is informed by the general distinction between a knowledge graph, a query, and compositional inference in CLUTRR, but is not a CLUTRR reproduction, natural-language benchmark, learned-extraction study, or real-data confirmation. All findings must be labeled synthetic and must not be used as evidence about historical causes.

The task should separate two stages: (i) graph reasoning from a supplied gold graph, and (ii) relation extraction from project-authored surface statements into a graph. Marker propagation is only evaluated in stage (i) initially. Stage (ii) is a distinct representation intervention and requires a parser/extractor baseline before H1 claims about extraction.

### Primary-source boundary

- Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4): Figure 8, printed p. 601, defines the nine-state recognizer over KODIAK link types and traversal direction; Table 2, printed pp. 597–599, defines path properties; Table 3, printed p. 600, defines compatible path-property pairs and proposed inference classes. The current implementation has a partial transcription of this mechanism, not the KODIAK semantic network or full FAUSTUS.
- Sinha et al. (2019), “CLUTRR: A Diagnostic Benchmark for Inductive Reasoning from Text,” [arXiv:1908.06177](https://arxiv.org/abs/1908.06177), DOI [10.48550/arXiv.1908.06177](https://doi.org/10.48550/arXiv.1908.06177): §3.1 distinguishes rule base `R` from grounded graph `G`; Appendix §1.2 lists the benchmark-specific kinship relations and rules. The paper says that its deterministic rules were selected to avoid ambiguity. Those kinship rules do not define Norvig's KODIAK link alphabet, so they are not imported into this task.

## H — hypotheses

- **H1-synthetic:** With the nine-state marker recognizer and collision proposer fixed, graph structures that preserve the necessary relation path yield higher target-relation accuracy than controlled corrupted graphs.
- **H2:** **NOT_TESTED.** No teacher representation or attention-free end-to-end system is in this protocol version.
- **H3:** **NOT_TESTED.** No tuned lightweight neural baseline or resource-matched comparison is included.

The previous oracle-versus-corruption pilots already provide synthetic evidence of graph-quality sensitivity for a narrowly hand-authored Double Elaboration task. This study must introduce a distinct, preregistered task, not re-label those results as confirmation.

## T — minimum design to freeze before generation

**Interface correction from v1:** CLUTRR uses its own kinship predicates and Horn rules (Sinha et al., 2019, Appendix §1.2); Norvig's Figure 8 and Table 2 instead recognize typed KODIAK primitive-link path shapes (`I`, `D`, `S`, `C`, `F`, `V`, including inverse traversals), and Table 3 maps pairs of path properties to candidate inference classes. The CLUTRR predicate algebra cannot be directly assigned to those primitive-link labels from either source. Therefore v2 does not import a kinship algebra or claim that marker passing implements general Horn-rule closure.

Task: construct project-authored directed labeled graphs using only the source-transcribed primitive-link alphabet and inverse flags. Use two distinct marker origins. The primary class is Double Elaboration, whose Table-3 pairing is `(Elaboration, Elaboration)`. A positive graph has one intended junction reachable from both origins by paths in the Table-2 Elaboration language (`I D* S C D*`) and no other shared accepted concept. Negative controls are: (N1) one origin has a near-miss path that fails the Elaboration language at the final `C` link; (N2) both origins have valid Elaboration paths, but to different, disconnected junctions. Target is the intended junction for positives and the absent shared junction for negatives. Include 0–2 `D` repetitions in each starred segment, graph-size-matched irrelevant branches, and class-balanced labels. A separate negative control checks a same-marker pair at a shared junction; it must emit no collision, but is excluded from the primary binary accuracy metric because it tests marker-identity filtering, not target answer detection. Gold labels come from an independent Table-2 pattern matcher and explicit Table-3 pairing, not from the implementation under test. Ambiguous graphs with more than one valid target are excluded by construction and reported by an independent ambiguity audit.

There is no model fitting in this study, so a conventional train/validation/test split is not applicable. Use fixed development fixtures solely for implementation debugging and a disjoint locked evaluation set of graph templates and entity IDs. Do not inspect evaluation predictions until the generator, gold labeler, and analysis code are frozen. The development set uses path templates with both `D*` counts equal to 0; locked evaluation templates cover all nine (prefix-D count, suffix-D count) pairs in `{0,1,2}², with fresh entity IDs. Irrelevant branch placement is generated by an independent seed. Since this is a graph-input mechanics study, it has no natural-language surface-template split. A future text realization/extraction study must be separately versioned.

Use exactly three evaluation seeds `[111, 222, 333]`, with 90 base graphs of each class (positive, N1, N2) per seed and exactly 10 graphs in each of the nine locked path-shape strata. This yields 810 base graphs and paired gold/degraded predictions. The positive-class target is the unique shared endpoint. For N1, the left path's final `C` traversal is replaced by `C` inverse; the designated target is the right path's endpoint, which is not an accepted shared Elaboration endpoint. For N2, valid Elaboration paths end at two disjoint endpoints; the designated target is the left endpoint. Entity IDs are unique per example. Store raw per-query graph edges, marker origins, target, independent gold label, and system candidates; use only project-authored data.

Comparison stages:

1. O: gold graph and gold marker origins through fixed marker engine (diagnostic ceiling).
2. A: hand-authored graph through the same engine.
3. B: degrade each edge independently: drop with probability `.25`; among surviving edges, relabel with probability `.15` to a uniformly sampled different label from the 12 `(I,D,S,C,F,V) × {forward,inverse}` directed labels; then add exactly two uniformly sampled directed distractor edges between distinct existing nodes, with label sampled uniformly from the same 12. Use independent corruption RNG seed `evaluation_seed * 10000 + example_index`. These rates are fixed, not tuned on evaluation. No separate C condition is tested.
4. BFS/path-enumeration baseline with identical graph and query, labeled as a search baseline rather than FAUSTUS.
5. F/G: a small non-attention model only in a later version, trained and tuned under a declared budget.

Primary metric: exact target-candidate detection accuracy on paired gold/degraded graphs, macro-averaged across positive/N1/N2 and the nine path-shape strata. Secondary metrics: positive recall, negative specificity by negative type, edge precision/recall, ambiguity audit count, number of candidate collisions, state expansions, transition attempts, persistent graph bytes, and query latency. Report the gold-to-degraded accuracy difference with a stratified paired bootstrap: 10,000 replicates, resampling base graphs with replacement within each seed × class × path-shape stratum; bootstrap RNG seed `27182818`. Show each seed separately. No speed claim from unmatched code paths or one-shot wall clocks.

## D — decision criteria

H1-synthetic PASS only if (a) the independent gold labeler agrees with the current recognizer/proposer on all uncorrupted positives and negatives; (b) the paired accuracy gain of O over the preregistered degraded representation has 95% bootstrap CI lower bound above zero; and (c) the gain is positive in every fixed seed. Any labeler disagreement before evaluation is a protocol/implementation failure and blocks the run; it is not counted as a model FAIL. The result establishes only sensitivity to this graph-quality intervention. FAIL if the gain interval's upper bound is at or below zero; otherwise UNCERTAIN. H2/H3 are NOT_TESTED.

## C — competing explanations

The generator may favor path composition by construction; the rule algebra may leak the answer; label imbalance, pattern frequency, or template artifacts may dominate; and the marker mechanism may receive a cleaner query than a real parser would. Oracle graph performance does not demonstrate extraction or deployment feasibility. BFS may be a stronger or faster implementation for this bounded path task. These explanations require explicit controls and should narrow, not inflate, conclusions.

## U — uncertainty and limits

Synthetic rules are not natural language knowledge; held-out combinations test compositional generalization only within the chosen finite algebra. Three seeds are screening, not strong population-level evidence. If the algorithm's actual query decomposition, ambiguity handling, or task semantics differ from the hand-built interface, the study does not validate the complete FAUSTUS/KODIAK system. This protocol has not yet been run and is not a preregistered confirmation.

## Resume checklist

1. Freeze this Table-2/Table-3 task definition and code hash before generating evaluation examples.
2. Implement an independent pattern matcher and ambiguity audit; require complete agreement on development fixtures before proceeding.
3. Freeze disjoint development/evaluation graph-template lists, seeds, and corruption rates; archive generator/config hashes before running the locked evaluation.
4. Verify entity and graph-template disjointness; no language template is involved.
5. Document that marker origins are supplied and no text parsing, KODIAK semantics, or agenda acceptance is present.
6. Run once, preserve all predictions including failures, and label the result a synthetic H1 screen, not confirmation on real data.

