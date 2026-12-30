# R101 pilot 002 author-side source audit addendum 001

Date: 2026-12-10. Status: **BLOCKING STATIC DEFECTS FOUND AND CORRECTED; INDEPENDENT SOURCE REVIEW STILL REQUIRED; NO PILOT-002 ROWS OR LABELS GENERATED.** This is an author-side source audit. It is not an independent review attestation and does not open the registered data gate.

## Finding and correction

Static scope tracing of `scripts/audit_r101_teacher_pilot002_data.py::audit_labels` found that its per-query target check read `closure_map[(source, head, target)]` but did not define `closure_map` in that function. The similarly named local variable inside `replay_label_queries` is not in scope. Therefore the label auditor would raise `NameError` when it reached the first query in a generated graph, preventing the registered independent label audit from completing.

The auditor now computes `closure_map = closure(original['edges'], program)` once for each graph inside `audit_labels`, using its separate closure implementation imported from `scripts.audit_r101_teacher_pilot002_mechanics`. This preserves the intended labeler/auditor separation: the production labeler uses `experiments.r101_teacher_pilot002.mechanics.closure_depth`; the audit recomputes closure and adjudicates every query without importing that production function.

A second replay-integrity defect was found by static inspection: `scripts/replay_r101_teacher_pilot002.py` previously scored prediction rows using their own saved `answer` and `stratum`, and checked graph count but not exact graph/query inventory or input identity. A malformed or mismatched prediction artifact could therefore supply its own labels and strata and still produce a plausible replay summary. The scorer now archives `source`, `relation`, and `target` with each prediction. The replay independently reads the development requests, targets, and query-audit files; it requires exact graph/query ID coverage without duplicates, checks each saved input triple against its request, checks saved answer and stratum against audited files, and rejects non-finite logits or predictions inconsistent with the zero threshold. Accuracy is computed against expected audited targets and strata. Four-probe logits are also required to be finite. This is a provenance/integrity correction; it does not establish task quality or teacher adequacy.

The fix is a source-level correction only. No synthetic or registered pilot rows, labels, model outputs, or confirmation data were created or accessed for this addendum. The 28-file freeze inventory includes this auditor, so any prior review or freeze would be stale; the updated source must receive an independent exact-commit review before any pilot-002 generation.

## H / T / D / C / U

- **H:** The corrected auditor can complete per-query closure checks, and the corrected replay rejects prediction artifacts whose graph/query coverage, input identities, labels, strata, or threshold outputs do not match frozen development records.
- **T:** Trace the auditor and scorer/replay data flows; bind all corrected files to a fresh exact-commit review target; retain the data-generation gate.
- **D:** Static inspection confirms the closure local precedes its query loop and the replay now binds outputs to request/target/audit records. No execution result or task result is claimed. Pilot 002 remains `NOT_RUN_SOURCE_REVIEW_PENDING`.
- **C:** A subsequent independent reviewer may find additional defects; separate implementations can still share specification errors with the generator or protocol. Static tracing does not establish runtime behavior. Only independent exact-commit review and later staged input/label/replay audits can address these risks.
- **U:** No data-backed behavior, label correctness, replay behavior, teacher adequacy, H1/H2/H3, performance, or resource result was evaluated.

## Review continuation

The existing [review packet](R101_TEACHER_DEPTH_PILOT_002_SOURCE_REVIEW_PACKET.md) remains the scope/checklist, supplemented by this addendum. Review the corrected clean source commit and complete 28-file inventory, not an older freeze or attestation. The review packet's identity/independence/conflict requirements remain in force. No pilot inputs or labels may be generated until a valid passing exact-commit attestation is received and separately checked.
