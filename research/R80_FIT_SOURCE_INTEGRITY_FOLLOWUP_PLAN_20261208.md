# R80 fit source integrity follow-up plan (2026-12-08)

Status: **PLAN ONLY / NOT RUN**. No new data/model fit or held-out access is authorized by this plan.

## Scope

Explain and resolve R80 fit-only disagreements between generated ProbLog targets and the pinned QUITE source JSON answers before any fresh supervised run uses those rows. Keep three claims separate: target/IR compilation parity, reproduction of official fit labels, and semantic correctness of natural-language-to-target mapping.

## Hypothesis H

A subset of R80 fit answer mismatches is caused by deterministic serialization/identifier alignment errors in the constructed training targets (including entity placeholder mismatch), while the remaining finite numeric discrepancies may arise from source-answer precision or a different source execution convention. These are separate mechanisms; the hypothesis does not assert that either explains historical architecture failures.

## Minimum test T

1. Freeze pinned source commit and per-file hashes for all fit JSON and ProbLog premise/QE files; independently reproduce the train-row alignment and exact block extraction.
2. Retrieve/document the upstream answer-generation or scoring convention, including entity placeholder normalization and numeric precision. If no authoritative convention exists, mark it unresolved rather than guessing.
3. Replay all fit QEs in (a) raw source target form, (b) only source-documented deterministic normalization, and (c) compiled IR route. Keep route outputs separate.
4. Report exact-status counts, all numerical deltas, per-subnetwork mismatch clusters, and source hashes. Use no dev/confirmation/test data. Any post-hoc repairs stay diagnostic and cannot become a pass criterion.

## Decision D

- `PASS_SOURCE_CONVENTION`: every fit row's execution status and numeric answer is reproduced under the documented deterministic convention, using a tolerance justified and frozen from the upstream answer serialization before computing results.
- `FAIL_SOURCE_CONVENTION`: one or more source-hashed rows still disagree, a target cannot be aligned deterministically, or the source convention makes the task unidentifiable. Preserve mismatches and exclude the affected corpus from supervised learning until resolved by a preregistered data policy.
- `UNCERTAIN`: answer-generation or normalization documentation is unavailable, making the tolerance/adapter choice ambiguous. Do not train/evaluate on the affected rows as if they were clean labels.

## Counter-hypotheses C

- The official JSON labels were produced by a different ProbLog/backend version or by a full network/context not represented in the R80 subnetwork archive.
- The JSON answers are rounded or thresholded under a different precision rule.
- The present solver's semantics or benchmark-specific query adapter are wrong despite pairwise original/compiled parity.
- The entity substitution probe is an accidental fit to observed labels rather than the intended mapping.

## Uncertainty U

The paper gives the high-level answer-generation method: probabilities are calculated from the underlying subnetwork model, and QE pairs are manually checked/corrected. The exact numerical implementation, precision provenance, and entity-normalization convention have not yet been established. The observed CHILD `person`/`child` mismatch is direct source evidence, but the successful substitution probe was chosen after inspecting the errors. Four other numeric discrepancies remain; the ALARM QE 2 delta is not changed by substituting the known ALARM premise 17 value. The 1e-6 comparison tolerance used so far is exploratory and was not preregistered.

## Evidence already available

- [Fit-answer audit attempt 002](../results/r80_fit_gold_answer_audit_20261208_attempt002/README.md): 153 QEs, 20 source-answer discrepancies; fit-only.
- [R80 fit target source anomaly audit](../results/r80_fit_label_anomaly_20261208_attempt001/README.md): one ALARM narrative/target discrepancy; it does not explain QE 2 under the recorded one-row intervention.
- [Typed IR attempt 003](../results/r80_fit_ast_ir_roundtrip_20261208_attempt003/README.md): source/compiled parity does not imply gold-label parity.

No new fitting should consume the affected examples until this plan is completed or the protocol explicitly identifies clean rows with a source-validated rule. Overall research goal remains ACTIVE / NOT COMPLETE.

## Source-code audit update (2026-12-08)

Pinned repository and primary-paper inspection resolves the official evaluation tolerance and the high-level label source, but not the exact label-generation implementation:

- The upstream `NumericEvaluator` uses `math.isclose(pred, target, rel_tol=1e-4)` (Python default `abs_tol=0.0`). Its metric distinguishes valid wrong numeric outputs from invalid/error outputs. See [source audit artifact](../results/r80_fit_metric_audit_20261208_attempt001/README.md) and pinned source URLs in that artifact.
- The pinned dataset loader aligns the saved target block and copies the JSON answer; the inspected repository does not implement the process that generated the stored JSON answers. `query_numeric_problog` describes downstream evaluation and maps exceptions to -1, but does not define source JSON answer generation or a `query(Goal,true)` normalization.
- Re-scoring saved fit outputs under the exact upstream metric gives 126/147 numeric accuracy, 5 wrong numeric outputs, 16 numeric-answer error outputs, and 6/6 negative invalid-answer cases detected. The `person`→`child` fit probe remains post hoc; no official repository code establishes this normalization as canonical.
- The relative tolerance rejects gold zero versus any nonzero prediction, including INSURANCE QE18 (absolute difference approximately 1e-6). The earlier absolute-tolerance match count should not be used as an official score.

The paper (Schrader et al., 2024, DOI 10.18653/v1/2024.emnlp-main.153) says answer labels are calculated from the underlying subnetwork and all QE pairs are manually checked/corrected (§3.3.2–3.4); Appendix D uses standard `query/1`. The implementation, precision source, and entity-normalization choices remain unavailable in the pinned repo. Next, bind each R80 subnetwork to its underlying Bayesian-network variables and reproduce the paper-defined deterministic probability calculation if those model files are licensed and available; otherwise record this as an upstream reproducibility limit. Use the official evaluator metric for benchmark scores, and keep exact target/source integrity as a separate criterion. The local adapter must remain labeled as an interpretation until an authoritative convention is found.

## BNMA ALARM candidate follow-up (exploratory, fit-only)

BNMA record 79's asset is explicitly CC-BY-SA and has a strong structural/parameter match to QUITE `alarm0` (7/7 node parent structures; 146/150 CPT cells). It is parent-closed, so no parent marginalization is required for this candidate. Exact upstream mapping remains unconfirmed. Enumerating this candidate against the 18 official fit answers gives 14/18 under the official relative tolerance; a post-hoc `MINVOLSET` prior-only sensitivity check gives 17/18, leaving the already-observed QE2 label mismatch. The asset's PRESS `ZERO=0.05` cell agrees with the text's 5/100 but differs from the fit target's 0.5, strengthening a likely target transcription-error interpretation without proving its provenance. See [structural attempt 001](../results/r80_alarm0_bnma_candidate_20261208_attempt001/README.md) and [posterior attempt 002](../results/r80_alarm0_bnma_candidate_20261208_attempt002/README.md). Do not silently repair these rows; the next test must confirm source identity or remain conditional.
