# R70 scope and replay audit

Date: 2026-12-06  
Status: **READ-ONLY AUDIT; no R70 inputs were regenerated or rescored.**

## Purpose

This note checks what the R70 positive result demonstrates, which costs are timed, and what the archived replay actually verifies. It does not revise R70's preregistered hypotheses or adjudication.

## Registered outcome

R70 reports H2 and H3 PASS at Q=128 and Q=256 on three fresh program seeds, with nine program×model-seed cells per density. On its fixed synthetic one-step relation-composition task, a 16-rule table compiled from teacher probes retains answer quality and exceeds the fitted path-feature MLP's complete-path speed by a reported 2.88–3.18× lower CI bound at Q=128 and 4.07–4.23× at Q=256. All comparison paths start from already structured entity IDs and relation-labeled edges. This supports a narrow compiled-executor claim; it is not evidence of text-to-graph acquisition, recursive inference, or historical causation.

## Cost boundary audit

The evaluator times per-graph JSON deserialization and route-specific graph/query conversion, execution, and answer production. Thus marker timing includes edge indexing and one-step closure; MLP timing includes path-feature construction and model execution; teacher timing includes tensorization and R-GCN execution. Checkpoint/table loading is reported separately, and route-isolated RSS includes artifact loading. The compared serving input is an already structured JSON graph.

The following costs are outside the timed online route and therefore remain unmeasured for an end-to-end language application:

- extraction of entities, relations, and evidence from raw text;
- semantic disambiguation, confidence estimation, contradiction handling, and graph updates;
- offline teacher fitting and rule extraction amortized over deployment volume;
- refresh/recompilation cost when source knowledge changes.

Per-seed teacher and MLP fit times are retained in the training artifacts. **Correction (2026-12-06):** the archived `extraction/extracted_rules.json` files also retain `extraction_wall_seconds`; I previously missed those fields in my inspection. Each value measures the extraction batch that probes, compiles and writes tables for all three teacher seeds: 0.033445 s (program 6803), 0.034613 s (6827), and 0.034465 s (6841). Individual per-seed extraction time is not recorded. The corrected post-hoc diagnostic reports the earlier zero-extraction scenario and conservatively charges the full three-seed batch to each individual seed. For H3, the revised median changes only from 245,944 to 245,992 graph-cluster requests at Q=128 and from 122,664 to 122,688 at Q=256; ranges become 169,647–435,733 and 83,790–216,437. For H2, teacher fitting cancels; charging the full extraction batch yields 2–3 cluster requests at Q=128 and 1–2 at Q=256 (lower scenario 0 because the measured marker-load advantage offsets the zero-extraction setup). These are point scenarios without confidence intervals, not new decision gates. R70's registered H2/H3 PASS remains unchanged. The corrected report and script are [r3 lifecycle correction](../results/r70_lifecycle_amortization_20261206_r3/README.md) and [analyzer](../scripts/analyze_r70_lifecycle_amortization_r3.py); r2 remains preserved unchanged.

## Replay and independence audit

`scripts/replay_r70.py` loads the archived teacher and MLP checkpoints and recomputes their predictions, the marker predictions, accuracy summaries, and bootstrap intervals from the committed input graphs. It checks these against archived prediction rows, metric values, timing arrays, and bootstrap reports. This is a separate replay program and data path, useful for detecting artifact/input/output drift.

It is not an independent implementation of the teacher or MLP: the replay imports the same model definitions, runtime, and path-feature code used by the evaluator, and loads the same fitted weights. It therefore does not rule out shared semantic or implementation defects in those components. The marker rule table is checked through a separate extraction audit against an auditor-only program definition, which gives a stronger independent check for the narrow rule-compilation claim. Report “independent replay” as artifact/prediction replay, not as fully independent model reimplementation.

## Status by hypothesis and boundary

| Claim | R70 evidence | Status |
|---|---|---|
| H1: improved representation with fixed classical mechanism | Not tested; no classical-vs-modern representation contrast | NOT_RUN |
| H2: teacher behavior compiled into a lightweight executor | Pass on the registered synthetic structured-input task | PASS, narrow scope |
| H3: classical marker executor vs simple contemporary lightweight baseline | Pass vs the registered path MLP on the same task | PASS, narrow scope |
| Natural-language structure acquisition and its full serving cost | Not included in the R70 input interface | NOT_RUN |
| Historical failure caused primarily by representation limits | No historical causal test | NOT_ESTABLISHED |

## Next discriminating experiment

Before any new confirmation scoring, select a rights-cleared, independently annotated task where the serving input begins as text and requires constructing explicit relation/role structures. Register a frozen parser/encoder route and charge its complete online cost. Keep H1 fixed-mechanism representation comparisons separate from H2 teacher-to-structure transfer and H3 comparison against a competent small neural model. If no suitable public task with defensible labels and rights is available, author a fresh task with independent semantic review; do not recycle opened R19 or R75 material as confirmation data.

The R75 semantic-review gate remains closed. Its human-review dependency does not block this audit or task/provenance research. Overall research objective remains **ACTIVE**.
