# HRR evidence synthesis and next-cycle boundary

Date: 2026-12-26. Status: **HRR SYNTHETIC CAPACITY EFFECTS DOCUMENTED; H3 NOT_ESTABLISHED; NO NEW EXPERIMENT.** This synthesis joins the project's own completed HRR records with the recent external paper audit. It does not pool their estimates or upgrade any exploratory/mechanics result to H1/H2/H3.

## Evidence map

| Record | What it establishes | What it does not establish |
|---|---|---|
| [R4 dimension/load capacity](../results/hrr_capacity_20261204/README.md) | On project-generated one-hop memories, exact retrieval falls as facts per memory rise and improves with dimension. At 16 facts, mean accuracy is 64.1% at D=128 and 90.8% at D=2,048; at 32 facts it is 42.3% and 83.2%. Three codebook seeds reproduce the registered directions. | No neural comparator, language, symbol OOD, H1/H2, H3, or broad architecture limit. This is a closed-vocabulary mechanism characterization. |
| [R4 associative-memory gate](../results/hrr_assoc_memory_20261204/README.md) and [validation tuning](../results/hrr_assoc_validation_tuning_20261204/README.md) | The exact dictionary is 100% on the 16-fact validation task. The MLP rose from 46.83% to 72.45% after the permitted validation-only widening, still below the frozen 95% adequacy gate. | The test split was not generated. H3 is `NOT_RUN`; there is no HRR-versus-competent-MLP outcome. The MLP result is not evidence that HRR wins. |
| [R4b keyed-feature diagnostic r3](../results/hrr_keyed_feature_diagnostic_20261205_r3/README.md) | Explicit exact-key feature construction gives 100% validation accuracy to logistic regression and the dictionary; the keyed model is slower than the dictionary on the measured in-memory path. | The feature construction itself performs the lookup; it is not a learned representation or H1/H2/H3 result. Validation data are already used and remain closed to confirmation. |
| [R4c noisy-query diagnostic](../results/hrr_noisy_query_20261205_r1/README.md) | In the synthetic noisy-key condition, HRR accuracy depends on memory load and dimension; a direct pair-code decoder remains at 100% over the registered conditions. The accuracy archive has independent replay. | The first timing comparison was incomplete and invalid. The result does not show a runtime advantage, language robustness, or a general HRR limit. |
| [Kumar (2026) HRR composition paper audit](HRR_ZERO_SHOT_COMPOSITION_PAPER_AUDIT_20261226.md) and [aggregate addendum](HRR_ZERO_SHOT_COMPOSITION_PAPER_AUDIT_ADDENDUM_001_20261226.md) | The author-saved rounded aggregates match the preprint. Source inspection found train/test path-construction, set-valued scoring, and entity-codebook mismatches. | No data/model replay occurred. The paper does not provide project-grade H3 full-path comparison; its reported failure is not adopted as an essential HRR limit. |

## H / T / D / C / U

- **H:** On the project's bounded synthetic one-hop tasks, increasing HRR dimension mitigates superposition loss, but current evidence does not show HRR is more accurate or more efficient than a competent exact/learned comparator at the registered operating point.
- **T:** Reconcile only already-archived R4 capacity, validation, keyed-feature, noisy-query and external-source records; do not open closed splits or rerun the same hypothesis.
- **D:** Synthesis classification: `CAPACITY_EFFECT_SUPPORTED_IN_REGISTERED_SYNTHETIC_SCOPE`; `H3_NOT_ESTABLISHED`; `H1_NOT_RUN`; `H2_NOT_RUN`. No overall pass/fail is inferred.
- **C:** The synthetic generators use small closed vocabularies and one-hop keyed retrieval. Their exact dictionary baseline is structurally privileged; the MLP adequacy failure leaves H3 unresolved. A neural HRR cleanup or new symbolic encoding could change the result, but would require a distinct preregistered task and full-path cost.
- **U:** No natural-language source, independent semantic label set, or registered H3 test result is available in this HRR line. The external preprint has not been independently reproduced, and its data rights/split overlap were not checked.

## Decision

Do not spend more budget on another dimension/noise sweep or the R4 test split under the current inadequate-MLP protocol. Keep HRR as a representation/executor candidate with a demonstrated capacity tradeoff, not as a proven efficient architecture or rejected family. A future HRR study must change the question materially (for example, a justified multi-hop executor task with all graph facts supplied to each method, corrected set-valued scoring, entity-only output candidates, matched lightweight neural/exact controls, and complete-path resource measurement) and be preregistered before any new data or test run.

The next program-level bottleneck remains independent review for the controlled property-inheritance and R75 routes. Source-only candidate work can continue while those human gates remain closed; those gates cannot be substituted by this HRR synthesis. Overall objective remains **ACTIVE / NOT COMPLETE**.
