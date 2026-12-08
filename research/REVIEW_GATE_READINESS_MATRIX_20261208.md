# Independent-review gate readiness matrix (2026-12-08)

Status: **READINESS AUDIT; external review not supplied; no gate crossed.** This document identifies which independent human decisions are still required, what existing artifacts they bind to, and the first permitted action after each gate. It is not an agent's operations manual and does not substitute for a reviewer.

## Why the program is not currently able to make a new confirmatory semantic claim

The limiting dependency is not merely an unavailable dataset. The most mature direct FAUSTUS H1 candidate, R75, requires independent judgments that cannot be reconstructed from the project author's own analyses, code, model outputs or current workspace. The deeper R101 structured candidate separately requires independent review of an exact source freeze before generating even its fit/development pilot. Neither can be advanced by copying the other candidate's review or by treating software mechanics checks as semantic/source review.

## Gate matrix

| Candidate/gate | Required independent input | Existing preparation | Current state | First action after gate passes |
|---|---|---|---|---|
| R75 sentence semantics | 140 exact-form decisions on truth conditions, direction, C/F distinction, unintended entailments and naturalness; reviewer identity/affiliation/conflict must establish independence | v8 r7 review packet and exact 140-form workbook; freeze verifier rejects missing fields; source crosswalk and semantic contract | **Missing.** All 140 decisions blank; independent identity has not been established. | Preserve worksheet; create additive registry version that binds every exact-form decision; run strengthened registry/source/overlap gates. |
| R75 trigger/tag and shortcut review | Per-form primary trigger phrases and tags, with independent-human role/date/rationale; explicit disposition for exact cross-split trigger overlaps | Separate trigger/tag packet; Amendment 007+008-bound fail-closed verifier; exact-overlap linkage checks and negative-path fixtures | **Missing.** No accepted external worksheet; current r7 is stale under the tightened amendments. | Bind reviewed phrases to the new registry, generate overlap report, adjudicate every exact cross-split overlap; rerun all freeze gates. |
| R75 code/data generation gates | No human input if earlier review clears; software/data mechanics and dependencies still need successful gates | Partial DFA/oracle mechanics, corpus generator and runner components, MiniLM assets hash-audited; multiple source/handoff audits exist | **Not all ready.** R75 H1 runner/source integration and end-to-end independent replay/timing limitations remain; the preregistration identifies generator/environment audits as pending. | On a clean newly frozen reviewed candidate, run only authorized mechanics and environment checks first; create fit/development rows only after all hashes and independent audits pass. |
| R101 exact-source review | Independent source reviewer must inspect the complete frozen teacher-pilot source set and record an attestation bound to its exact clean commit | C/G/O mechanics engines, exhaustive finite-domain checks, implementation, auditors, freeze scripts, review-gated execution guide | **Missing.** Pilot code exists, but no matching exact-commit attestation. | Reviewer records exact reviewed commit; freeze script and input-only generator verify it; generate only the registered fit/dev inputs. |
| R101 adequacy pilot | No further independent semantic review once source attestation exists, but data/oracle audits remain required | Registered depth-1–4 pilot; independent fixed-point labeler; label and result verifiers; complete execution guide | **NOT_RUN.** Fit/dev labels, training and scores do not exist. | Pass input audit, generate labels, pass independent label audit, fit per-program teacher, score every registered depth/program cell, and apply the frozen adequacy gate. |
| FOL-NLI alternative | Exact author-controlled generation/lineage protocol and independent task/split validation; offline pinned solver | Source-only candidate audit; Apache-2.0 dataset card observed; code snapshot and grammar inspected | **Not selected / prerequisite gap.** Data rows and solver untouched; grammar does not establish release lineage. | First establish an independent lineage-disjoint protocol and offline solver without accessing quarantined preview examples; then decide whether the task is distinct enough to preregister. |

## Prepared work versus post-review work

### R75

Already present: gated H1 runner, registry/corpus gates, a separate H1 replay verifier, hand-authored path/oracle fixtures, five-fold grouped model selection design, pinned model-asset hashes, and a data-free runner self-check. The fixture and self-check do not validate the English labels or a real model/data run. The pinned ONNX files were hash-audited but the model was not loaded or invoked. The independent verifier has not been exercised against a newly authorized real corpus; it checks saved timing arithmetic and a positive RSS field but cannot reproduce elapsed duration or operating-system RSS. R75 has no registered speed PASS criterion, so it cannot establish the project's 2× efficiency target regardless of H1 outcome.

After independent reviews, work still remains in this order: make an additive registry binding the exact judgments and trigger decisions; verify reviewer identity/conflicts; produce and adjudicate the exact cross-split overlap report; run registry/source/mechanics/environment gates; generate only fit/development archives; independently audit them; invoke the pinned model; score the development gate; independently replay the whole result; and create confirmation only after the frozen gate passes. Any H1 result would still need a separate lifecycle/full-path H2/H3 study for efficiency claims.

### R101

Already present: exact-source freeze/attestation guard, fresh input builder, independent input/label audits, separately implemented labeler, depth-1–4 teacher, fit/score/replay code, fixed-point mechanics checks, and a five-run same-host microprofile. The profile is budget evidence, not model adequacy or performance evidence.

After the exact source review and matching attestation, the next permitted action is limited to the registered fresh fit/development pilot: input generation → independent input audit → label generation → independent label audit → three program-specific teacher fits/seeds → one-shot development/table-probe scoring → independent replay. There is no confirmation split in this teacher pilot. A `PASS_ADEQUACY` would authorize drafting a separate H2/H3 preregistration; it would not constitute H2/H3 evidence or authorize deeper/final confirmation.

## Fail-closed handling already in place

- R75 blank sheets correctly remain unready. Structural fixtures only validate the checker; no fixture row is treated as human-reviewed.
- R75 Amendment 007 requires form-linked trigger annotations and exact cross-split overlap adjudication; Amendment 008 requires a declared independent-human role. These checks bind provenance but cannot prove truth or identity on their own.
- R101 generation requires a review attestation whose `reviewed_commit` matches the frozen source commit. The attestation must be independent; a synthetic fixture cannot satisfy it.
- R80–R82 and R104 development records are already exposed/closed and cannot be repurposed for tuning, confirmation, or post-hoc “fixed” reruns.

## H/T/D/C/U

- **H:** If an exact required reviewer response is absent, the registered data/model gates reject or prevent the candidate before restricted data generation/scoring.
- **T:** Read-only review of the current R75 review packet, registry/amendments, source-gate audits, R101 execution guide, and candidate status; no review forms, model outputs or task data were added.
- **D:** Candidate readiness classifications above. No H1/H2/H3 experiment was run; all cited gates remain closed as stated.
- **C:** A response may exist outside this repository/workspace; a self-declared role may not prove independence; even a valid response may request wording redesign and invalidate current hashes.
- **U:** This is an artifact-readiness review, not an external identity investigation or proof that every gate has no hidden issue.

## Reopen rules

1. When review arrives, verify reviewer identity/conflict and exact worksheet/commit binding before changing candidate status.
2. Preserve the raw response and original candidate; create an additive reviewed candidate with fresh hashes.
3. Record every rejection, overlap, wording correction and resulting amendment. Do not weaken criteria to fit the response.
4. Re-run only the checks authorized by the candidate's ordered gate, using immutable output paths.
5. If no independent review is available, maintain `NOT_RUN` and pursue source-only analysis or a genuinely different task whose semantic/oracle review can be independently performed; do not substitute agent self-review.

## Relevant artifacts

- R75 main protocol and current review packet: [`R75_FAUSTUS_RELATION_STRUCTURE_TRANSFER.md`](R75_FAUSTUS_RELATION_STRUCTURE_TRANSFER.md), [`v8 r7 reviewer packet`](R75_CANDIDATE_V8_R7_REVIEW_PACKET.md), [`v8 r7 semantic workbook`](R75_CANDIDATE_V8_R6_REVIEW_WORKBOOK.csv), and [trigger/tag worksheet](R75_CANDIDATE_V8_R7_TRIGGER_TAG_WORKSHEET.csv).
- R75 gate audits: [`trigger metadata freeze-gate audit`](R75_TRIGGER_METADATA_FREEZE_GATE_AUDIT_20261207.md), [Amendments 007](R75_PREREGISTRATION_AMENDMENT_007.md) and [008](R75_PREREGISTRATION_AMENDMENT_008.md), plus [`registry audit spec`](R75_TEMPLATE_REGISTRY_AUDIT_SPEC.md).
- R101 review-bound execution guide: [`R101_TEACHER_DEPTH_PILOT_002_EXECUTION.md`](R101_TEACHER_DEPTH_PILOT_002_EXECUTION.md), [pilot protocol](R101_TEACHER_DEPTH_PILOT_002_PREREGISTRATION.md), and [`R101 mechanics/data boundary design`](R101_PROOF_DEPTH_INPUT_BOUNDARY_H2_H3_DESIGN.md).
- FOL-NLI remains conditional: [`candidate audit`](FOL_NLI_CLASSICAL_PROVER_CANDIDATE_AUDIT_20261208.md).

The overall goal remains **ACTIVE / NOT COMPLETE**. A completed readiness artifact does not count as experiment evidence or a research-cycle stop condition.
