# ExplaGraphs executor feasibility — 2026-12-08

Status: **DESIGN SCREEN FAIL for a source-faithful FAUSTUS executor; NOT_RUN for H1/H2/H3.** This is a metadata and primary-source design audit. No dataset payload, examples, split rows, or model outputs were accessed.

## H / T / D / C / U

- **H:** ExplaGraphs' published annotations provide enough formal edge semantics to define an independently checkable, source-faithful path executor for support/counter stance.
- **T:** Compare the task's declared graph semantics and annotation protocol against Norvig's explicit path language and the repository's bounded marker recognizer. Require an edge-label composition law, inference oracle, and non-circular target without opening data.
- **D:** Advance only if the sources define rules sufficient to derive stance from graph structure and relation labels, independently of the annotated graph's stance-directed edge selection. Otherwise do not call it a marker-passing benchmark.
- **C:** One could invent rules over ConceptNet relations or treat connectedness as evidence; either choice may produce a runnable program but would add a new task semantics, not execute the published annotation semantics. Gold graph edges could themselves encode the target stance.
- **U:** Source-only audit. No row-level ambiguity/shortcut audit, no graph-level agreement analysis, no examples, and no empirical performance evidence.

## Finding

The gate fails. Saha et al. define explanation graphs as directed connected DAGs whose commonsense relations help connect belief and argument concepts; graphs are judged as a whole for whether they support, counter, or incorrectly represent a stance, and are refined after human verification. The paper describes a bounded ConceptNet-derived relation inventory, but does not provide formal composition/entailment axioms mapping arbitrary typed paths to stance. Its three-verifier procedure evaluates a proposed graph's stance rather than annotating independently compositional edge rules. Thus a graph parser could study acquisition of human-reviewed structures (H1 representation quality), but running Norvig's path-half recognizer on these labels would not test the published task's reasoning semantics. A graph-only stance classifier or path-exists rule risks recovering stance choices already embedded in graph construction.

Norvig's marker recognizer instead depends on a particular KODIAK relation vocabulary and explicit regular path shapes: the relevant Elaboration half is `I D* S C D*`, the Filler half is `F^- S^- I D*`, and Table 3 proposes a collision class when compatible halves meet. ConceptNet-derived predicates in ExplaGraphs are not interchangeable with these ontology relations. The local implementation itself labels its scope partial and excludes KODIAK semantics and class-specific agenda acceptance (`experiments/faustus_minimal/marker_states.py`). Mapping one vocabulary to the other would require an independently justified ontology bridge, which the reviewed ExplaGraphs sources do not supply.

This is a **task/executor fit failure**, not evidence that marker passing is intrinsically limited, that ExplaGraphs annotations are poor, or that historical failures arose from representation construction. No H1/H2/H3 claim follows. ExplaGraphs is parked for FAUSTUS execution. It may be reconsidered only as a separately named graph-construction H1 study with one fixed downstream structural consumer, explicitly non-semantic claims, independent graph-quality evaluation, leakage/shortcut audit, and a competent text-to-graph baseline; that would not revive it as a stance-inference or H3 task.

## Source record

- Saha et al. (2021), “ExplaGraphs: An Explanation Graph Generation Task for Structured Commonsense Reasoning,” EMNLP, pp. 7716–7740, DOI [10.18653/v1/2021.emnlp-main.609](https://doi.org/10.18653/v1/2021.emnlp-main.609). Task definition §3; graph validation §4.2; source record and official links are also listed in the [candidate screen](SEMANTIC_GRAPH_DATASET_CANDIDATE_SCREEN_20261208.md).
- Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” *Cognitive Science* 13(4), 569–620, DOI [10.1207/s15516709cog1304_4](https://doi.org/10.1207/s15516709cog1304_4). Relevant relation vocabulary Table 1 p. 595; path halves Table 2 p. 599; collision classes Table 3 p. 600; combined recognition §8.2/Fig. 8 p. 601.
- Repository scope controls: [source-to-implementation crosswalk](R75_SOURCE_IMPLEMENTATION_CROSSWALK.md), [implementation evidence matrix](FAUSTUS_IMPLEMENTATION_EVIDENCE_MATRIX.md), `experiments/faustus_minimal/marker_states.py`.

## Decision and next step

Do not generate ExplaGraphs data or claim H1/H2/H3 from it under the FAUSTUS executor. Keep R75's independent human-review gate explicit. Continue metadata/source screening for a rights-cleared task that provides compositional semantics and an independent executor oracle; do not infer approval or completion from this design rejection.
