# R75: Fresh FAUSTUS relation-structure H1 study

Registered 2026-12-06, before any R75 examples, labels, model outputs, or evaluation data are generated. Status: **PREREGISTERED / GENERATOR_AND_ENVIRONMENT_AUDIT_PENDING**. The overall Legacy Architecture Revival objective remains ACTIVE.

## Why a new study

R19 tested eight project-authored primitive-link families with a partial Figure-8/Table-3 mechanism. Its frozen broad cue rules and gold graph scored 100% on validation; MiniLM B reached only 68.63% relation accuracy, 61.26% macro-F1, and 67.41% target accuracy. B labeled all F (filler) items as C (constraint) and all identity (`=`) items as distinctness (`#`). The validation adequacy gate failed, and its test examples were never generated. Preserve R19 as a candidate failure; do not modify or rescore its opened validation rows.

R75 asks only H1 on newly generated instances: can a modern offline representation improve a fixed symbolic path mechanism's end-to-end answer accuracy versus a competent frozen parser? R75 will use a smaller source-grounded relation subset, explicit semantic argument-role annotations, balanced contrasts, and new templates/entities. This is an H1 study; H2 (attention-free knowledge transfer) and H3 (classical mechanism versus lightweight neural mechanism) are explicitly **NOT_RUN** and require separate protocols. The task remains synthetic and cannot establish natural-language competence or historical failure causation.

## Historical source and scope

Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4), Table 1 (p. 595), Tables 2–3 (pp. 599–600), Figure 8 and §8.2 (p. 601). The R75 mechanism is explicitly the repository's partial nine-state recognizer and collision proposer, not full KODIAK or FAUSTUS. Recheck the link primitives and composition semantics against the paper before freezing any R75 relation set. R19's implementation and reports are inputs to failure analysis only; its examples and viewed validation scores are excluded from R75 generation, fitting, threshold choice, and evaluation.

## Candidate construction requirements (must pass before generation)

Before producing examples, freeze a machine-readable template/schema manifest and a separate semantic review. Requirements:

1. Choose at most five source-grounded relation types that feed an executable, source-traceable marker path; do not choose a relation merely because its wording is easy.
2. Include explicit minimal contrasts for the semantic confusion implicated by R19 (`C` constraint vs `F` filler). Exclude identity/non-identity because `=` and `#` do not participate in the selected Table-2/Table-3 path fragment.
3. Every sentence must have an independently declared source entity, target entity, relation, and inverse-direction label. Every label cell must have balanced positive and hard-negative forms. Do not provide argument spans to the models in the primary end-to-end comparison; add a separate oracle-span diagnostic. Use a fixed registered question grammar shared by A/B and measure its parsing directly; make no claim about free-form question understanding.
4. Split by semantic template lineage, lexical trigger family, and entity namespace. No lineage/entity surface crosses train, development, or confirmation. Include exact, near-duplicate, and cue-substring overlap checks against R1/R18/R19/R61/R63 project templates without opening their generated result data.
5. A's parser is developed from primary-source semantics and training surfaces only, then frozen before development generation. A must be a competent, coverage-reporting parser; do not use an intentionally narrow cue baseline.
6. An independent symbolic generator/verifier must derive labels and answer keys using a different implementation from the dataset renderer. Require 100% agreement on all rows and fixture coverage for inverse traversal, hard negatives, two-step paths, distractor cycles, and repeated relations. Identity symmetry and temporal/no-future checks are out of scope for this static two-path study.
7. Restrict data to project-authored synthetic sentences and CC0-1.0 project-generated records. Store no third-party text or model weights in the repository. State that pretrained-data overlap is unknown.

If any item fails, record it before generation and redesign without producing evaluation data. Do not call a shortcut-bearing or mechanically circular construction a successful benchmark.

## Independent hypotheses

- **H1 (tested in R75):** Holding the marker mechanism, query parser, and graph evaluator fixed, learned modern text-to-edge representations improve held-out-lineage answer accuracy over frozen competent source-derived parser A. The primary R75 question is story text-to-graph construction. Query parsing is a shared deterministic downstream component, scored separately; the primary H1 answer metric conditions on the registered valid query parse, avoiding conflation with graph construction. Score edge precision/recall/F1, role/direction accuracy, query parsing, exact graph match and final answer accuracy separately. Gold structure O diagnoses the executor only. H1 claim is limited to this controlled synthetic task, not natural-language or historical causation.
- **H2 (NOT_RUN in R75):** Transfer/compile an adequate high-performance offline teacher into an attention-free lightweight representation and compare full-path quality/resource cost under a separate preregistered study.
- **H3 (NOT_RUN in R75):** Compare marker execution with a tuned direct-answer lightweight neural mechanism on identical held-out inputs under a separate preregistered study.

## Groups and H1 gates

Groups in R75: **A** competent frozen source-derived parser plus marker; **B** learned MiniLM text-to-edge representation plus the same marker; **F** sparse TF-IDF/logistic extraction control (not H3); **O** gold structure plus marker (diagnostic ceiling only). All routes receive identical examples and raw question/story input, except O's explicit gold-structure diagnostic. H2 and H3 receive `NOT_RUN` and no claim.

- Before data: independent generator/oracle fixtures pass; dependency/model/code hashes match; frozen parser A and feature/linear-model B/F runners are committed.
- Development candidate gate: independently verified data/answers; O=100%; B each seed edge micro-F1 ≥0.90, macro-F1 ≥0.85, role/direction ≥0.90, query parsing ≥0.95, and target accuracy ≥0.90. A must be below 99.5% (otherwise H1 is non-informative); F is a diagnostic comparator. Gate failure leaves confirmation ungenerated.
- Confirmation: generate a fresh held-out template-lineage/entity split only after all code, environment and models are frozen and the development audit passes. Score once. Independent verifier recomputes data generation, predictions, costs, bootstrap intervals and decision. Any code/hash mismatch or incomplete archive => `FAIL`, never PASS.
- H1 PASS only if mean B target accuracy ≥90%, B−A ≥3 percentage points with paired 95% story-cluster-bootstrap lower bound >0, edge macro-F1 ≥0.85, role/direction ≥0.90, query parse ≥0.95, O=100%, and independent audit PASS. FAIL if the paired CI upper bound ≤0 or B misses 90%; otherwise UNCERTAIN. If A≥99.5%, `NOT_INFORMATIVE_CEILING`.
- Bootstrap: 10,000 paired replicates, RNG seed 7501, resample story clusters; average three B seeds within each query before cluster resampling and report seed-specific estimates. Store cluster-level outcomes and intervals.

## Registration state

The exact source-grounded relation subset and path coverage are in the [source crosswalk](R75_SOURCE_IMPLEMENTATION_CROSSWALK.md). The numeric R75 H1 amendment fixes rows, seeds, gate, statistics, model identity, environment plan and fixed query grammar. Amendment 002 sets 12/8/8 train/development/confirmation lineages while keeping all statement totals, query totals and decision thresholds fixed; it also clarifies the primary H1 outcome boundary. The first 140-form [template candidate](../experiments/faustus_r75/template_manifest_candidate_v1.json) was rejected before data generation after its audit found repeated label-exclusive vocabulary and prior cue-string overlap. Eight paired wording prototypes plus two S controls are under provisional author review. A follow-up audit found and corrected a substantive C/F target-role error: F must point to the actual filler object, while C points to its admissible type. See [prototype review](R75_PROTOTYPE_SEMANTIC_REVIEW.md), [registry audit spec](R75_TEMPLATE_REGISTRY_AUDIT_SPEC.md), and [r3 audit](../results/r75_paired_template_prototype_audit_20261206_r3/README.md). The broader [template semantic review](R75_TEMPLATE_SEMANTIC_REVIEW.md) remains a design contract. A fail-closed [registry validator](../scripts/verify_faustus_r75_template_registry.py) is implemented and correctly rejects the obsolete candidate schema; this is not a valid-registry pass. A complete accepted registry, independent corpus generator, overlap audit, installed hash-lock, runner and verifier must still be committed and independently checked before generating any R75 rows. The [hand-authored oracle fixture audit](../scripts/verify_faustus_r75_oracle_fixtures.py) compares mechanics against the fixed marker engine; it does not generate corpus rows. No R75 examples or evaluation data have been generated. Do not access R19 test data (none were generated), do not access unrelated closed tests, and do not treat this plan as project completion.

## Preservation and reproduction

Commit in order: this plan; source/implementation crosswalk and semantic review; numeric preregistration amendment; generated train-only code and independent verifier; locked dependency/model manifest; only then generate training data. Preserve every failed attempt under a distinct immutable output name with raw predictions, timings, source/model/code/environment hashes, checksums, and an adjudication report. Never overwrite prior evidence. Public results must distinguish synthetic feasibility, development, and confirmation.
