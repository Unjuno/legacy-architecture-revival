# R107 candidate-collision label distribution audit plan

Status: **analysis plan only; not an H3 preregistration; no registered split corpus generated.** R107 bits are Table-3 candidate-collision proposals, not accepted semantic inferences. This plan separates guaranteed planted support from any extra proposals enabled by noise and protects confirmation from label-distribution inspection. Its old prototype ID ranges are quarantined under [Amendment 013](R107_DESIGN_DRAFT_AMENDMENT_013.md); any registered execution must wait for fresh reviewed ranges.

## Arithmetic known before data generation

The draft has 500 graphs per split, 1,056 query tuples per graph (66 unordered marker pairs ×16 designated targets), and six candidate class bits. Each graph contains five distinct planted pair-type query tuples and six positive bits because the Elaboration/Filler pairing emits both Concretion bits. Therefore, before any noise interactions:

- 528,000 query tuples and 3,168,000 class-bit decisions per split.
- At least 500 positive query bits per class per split: prevalence lower bound 500/528,000 = 0.0947%.
- At least 2,500 positive query tuples per split: 5/1,056 = 0.4735% of tuples.
- At least 130,500 fit rows under the frozen sample recipe: 2,500 positive tuples plus 128,000 all-negative tuples (256 per graph).
- At this minimum support, the selected-row negative-to-positive ratio is 256:1; the per-class positive weight is capped at 10. The ratio reaches the cap boundary at 12,800 positive query rows per class; if positives exceed that count, the uncapped ratio falls below 10.

These are lower bounds from the fixed witnesses, not observed prevalence, semantic truth, or proof of GNN learnability. Noise may add candidate bits and positive tuples.

## H / T / D / C / U

- **H:** On the future fit/dev splits, the independent candidate-collision audit will reproduce the fixed planted support and quantify additional collision proposals introduced by distractor facts, without interpreting those proposals as semantically accepted inferences.
- **T:** After exact-commit review and preregistration, calculate all 1,056 queries for each fit/dev record using both the marker executor and independent regex-position oracle. Require exact per-query six-bit agreement before any model scoring. Separately replay the same queries against each record's witness-only subgraph. Report full-graph bits, witness-only bits, and the set difference (noise-enabled extra proposal bits) without changing the target labels. Audit counts by class, full six-bit mask (64 possibilities), query tuple, graph, density, split, and 20 seed clusters. Report per-graph zero/positive counts, co-occurrence, and cluster-bootstrap descriptive intervals. Do not inspect confirmation labels or counts until GNN adequacy, code freeze, and confirmation scoring are locked.
- **D:** Mechanical precondition: every graph includes all five planted query tuples and all six planted class bits; A and O agree exactly. Missing planted support or any oracle disagreement is a protocol/implementation failure and H3 is `NOT_RUN`. Distribution summaries themselves have no post-hoc pass threshold; they are descriptive and all 64 masks are retained. The existing GNN adequacy gates (dev macro-F1 ≥0.95 and recall ≥0.90 per class) remain unchanged.
- **C:** Noise-induced paths can add valid *candidate collisions* under the source transcription while remaining semantically rejected by downstream agenda/world-model processing. The witness-only subtraction describes provenance against that oracle, not semantic correctness. Duplicates, unbalanced graph difficulty, and graph clusters may affect support and uncertainty.
- **U:** No generated labels exist, so actual class prevalence, noise increment, mask frequencies, GNN adequacy, and H3 quality are unknown. The source-derived oracle and marker executor share formal semantics; agreement is not semantic validation. Confirmation remains unopened until the registered freeze.

## Required report fields

For each split, report the 6×class count table, denominator, tuple prevalence and bit prevalence, per-density and per-cluster counts, per-graph support quantiles, zero-support graph counts, all nonzero six-bit masks and their frequencies, pairwise class co-occurrence, witness-only support, noise-enabled extra bits, duplicate/rejected graph counts, and A/O exact agreement. Include cluster-level uncertainty for descriptive prevalence; do not pool the three model seeds as independent graph samples. Record fit sampling rows and actual per-class weight factors from fit labels only. For dev, record threshold-selection outputs. Confirmation label-distribution fields are produced only after the frozen confirmation evaluation, and may not trigger tuning or a revised pass criterion.

The arithmetic script [report_r107_label_distribution_contract.py](../scripts/report_r107_label_distribution_contract.py) checks only the fixed-count lower bounds. No noise sampling or label computation is performed by it. Next: independently review this audit plan together with the density allocation and exact-commit source, then freeze any changes before registered generation. Overall goal remains **ACTIVE / NOT COMPLETE**.
