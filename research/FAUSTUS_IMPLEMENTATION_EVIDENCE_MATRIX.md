# FAUSTUS implementation and evidence matrix

Status: **DATA-FREE SCOPE AUDIT**, 2026-12-07. This matrix consolidates the current code boundary against the primary-source audits. It adds no benchmark result and makes no historical-cause claim.

Primary source: Norvig, Peter (1989), “Marker Passing as a Weak Method for Text Inferencing,” *Cognitive Science* 13(4), 569–620, DOI [10.1207/s15516709cog1304_4](https://doi.org/10.1207/s15516709cog1304_4). Printed page numbers below refer to the article, not PDF viewer pages. The verified source and author-stated limits are recorded in [the bibliography audit](NORVIG_1989_BIBLIOGRAPHY_AND_LIMITS_AUDIT.md); the R75 task-specific mapping is in [the source-to-runtime crosswalk](R75_SOURCE_IMPLEMENTATION_CROSSWALK.md).

## Claim-to-code traceability

| Claim area | Primary-source scope | Current project artifact | Verification status | Safe interpretation / remaining gap |
|---|---|---|---|---|
| Path-shaped marker propagation | Table 2, pp. 599–600; Figure 8 and §8.2, p. 601 | `experiments/faustus_minimal/marker_states.py` | Bounded transition/path fixtures and independent Table 2 language matcher in `scripts/verify_faustus_minimal.py` | Finite recognizer mechanics for transcribed path forms. No unbounded proof, full KODIAK representation, or natural-language correctness claim. |
| Table 3 collision proposals | Table 3, p. 600; §8.2, p. 601 | `marker_states.py` collision proposer | Pair-shape and wiring fixtures | Candidate proposals only. Elaboration+Filler yields both Concretion and Relation Concretion; collision alone does not select or accept either class. |
| Agenda ordering and selection | §§9–10, pp. 603–614 | `experiments/faustus_minimal/agenda.py` | Focused mechanics and wiring verifiers | Only source-described partial ordering with caller-supplied validity, contradiction, identity, recency, focus, specificity and repair predicates. Not KODIAK's semantic evaluator or global coherence mechanism. |
| Antipromiscuity / candidate pruning | §8.3, pp. 601–603; §10, p. 612 | `experiments/faustus_minimal/antipromiscuity.py`, `candidate_filter.py` | Mechanics fixtures for explicit supplied inputs | No corpus-derived distributions, validated class-wide thresholds, or demonstrated quality/cost benefit. |
| Accepted facts and between-segment state | §§3, 9–10; project adapters | `fact_store.py`, `segment_runner.py`, agenda adapters | Caller-controlled mechanics fixtures | Does not reconstruct KODIAK fact identity, fact-to-link compilation, persistent marker lifetime, parser segmentation, or contradiction semantics. |
| View Application | §9.3, pp. 608–609 | `marker_states.py` Constraint/View pairing; `agenda.py` caller-supplied `rectifies_violation` and specificity | Path mechanics and agenda guard fixture pass; no external semantic labels | Constraint repair and candidate mapping remain caller supplied. ConMeC's binary metonymy/category labels do not provide the graph mapping or accepted-view gold needed for an end-to-end View Application claim; see the R87 candidate audit. |
| Text-to-structure acquisition | Norvig §2, pp. 574–575 and later parser-interface discussion | R19/R61/R75 feature/parser runners | Task-specific train/development/confirmation evidence only; see individual reports | Natural language remains a separate acquisition problem. R61/R63/R75 inputs and results must not be called full FAUSTUS performance. |
| Runtime advantage | Norvig §8.2 and §12, pp. 601, 617–618 | R21 search comparisons; R61/R63/R70/R65 mechanism comparisons | Workload/backend-specific archived measurements | Norvig explicitly says BFS may substitute for marker passing. No universal marker advantage; compare equivalent outputs on matched backends and include representation construction for the claim being made. |
| Historical performance cause | Norvig §12, pp. 617–619 | No direct historical reproduction | **NOT ESTABLISHED** | The source identifies representation, integration, search and coherence concerns. Modern task improvements do not prove which factor caused historical results. |

## Hypotheses kept separate

- **H1:** Current controlled evidence exists for selected generated tasks (for example, R61 MiniLM features outperform its exact-cue extractor); this is task-specific learned-representation evidence, not a causal historical explanation.
- **H2:** Some separate synthetic structured transfers pass, while R61 sparse transfer and other candidates fail. Every claim must retain its own frozen route and full-path cost boundary; a structure that calls MiniLM at runtime is not attention-free.
- **H3:** Several exact-graph workloads show conditional marker/path or compiled-rule advantages. R61's 169.29× figure is a steady-state supplied-graph comparison under native Python sets versus PyTorch CPU, and R21c finds only a ~12% path-free marker edge over BFS in its synthetic grid. Neither establishes an architecture-wide advantage.
- **Historical cause:** remains **NOT ESTABLISHED** independently of H1/H2/H3 outcomes.

## Reproduction and next gate

Run the following data-free checks from the repository root:

```bash
python scripts/verify_faustus_implementation_matrix.py
python scripts/verify_faustus_minimal.py
python scripts/verify_faustus_agenda.py
python scripts/verify_faustus_pipeline.py
```

The matrix checker validates referenced files and required claim boundaries; it does not prove source fidelity or semantic correctness. R75 remains **PRE-DATA** until the 140 frozen template reviews are independently complete and adjudicated, metadata issues are resolved, and the full freeze gate passes. Do not create or score corpus rows while that gate is closed. Next substantive evaluation should use the reviewed R75 task or a separately preregistered, independently adjudicated semantic task, with extraction, executor, decoding, offline conversion cost, multiple seeds and independent uncertainty reported separately.
