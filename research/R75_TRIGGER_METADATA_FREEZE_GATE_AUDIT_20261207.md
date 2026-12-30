# R75 trigger metadata freeze-gate audit

Date: 2026-12-07. Status: **STATIC SOURCE AUDIT / NO DATA / R75 FREEZE GATE REMAINS CLOSED**.

## H / T / D / C / U

- **H:** The R75 freeze verifier may allow a future registry through `PASS_FREEZE_GATE` without enforcing the registered per-form trigger-annotation and cross-split trigger-review requirements.
- **T:** Statically trace the registry specification, r7 metadata diagnostic, review-intake checker, and freeze verifier. Do not generate rows, load models, or alter the candidate registry.
- **D:** A gate gap is present if the verifier only checks that each trigger list is nonempty and does not bind it to the per-form human-reviewed worksheet or a reviewable split-overlap report. In that case, keep the candidate unfreezable until the contract and checker are reconciled.
- **C:** A future author may manually transfer reviewed metadata correctly, and human review of sentence semantics can notice cue issues. The question is whether the automated freeze gate makes that linkage reproducible and fail-closed.
- **U:** Static inspection does not exercise a frozen registry or establish that any R75 sentence is semantically valid. This report is not a review decision, corpus audit, H1/H2/H3 result, or historical-cause finding.

## Finding

The audit specification requires primary trigger(s) **for each exact form**, asks for train/validation/confirmation trigger overlap to be reported, and says overlap should be reviewed as a potential shortcut (without prescribing a numeric automatic cutoff). The r7 metadata audit already found identical label-level trigger inventories repeated across all 28 forms of each label, 100% cross-split Jaccard overlap, and nine forms with no declared trigger matching under its conservative token/suffix rule. Those findings are diagnostic, not semantic rejection.

The freeze verifier at `scripts/verify_faustus_r75_template_registry.py:199–200` checks only that `primary_triggers` is a nonempty list. Its status calculation returns `PASS_FREEZE_GATE` based on errors, human-review fields, and prior-cue hits; it does not require per-form annotation linkage or trigger-overlap adjudication. The separate `scripts/audit_faustus_r75_primary_trigger_overlap.py:41–117` computes surface matches and cross-split overlap, but always returns `METADATA_DIAGNOSTIC_ONLY`; it is not called by the freeze verifier and cannot fail the gate.

The new blank intake route is helpful but does not close that final linkage. `scripts/verify_faustus_r75_review_intake.py:135–146` requires the per-form trigger answer and tags to be nonempty, verifies identity against the exact registry text, and explicitly reports that the check does not edit or approve the registry. It does not verify that the returned `reviewed_primary_trigger_phrases` were transferred to the final registry's `primary_triggers`, nor bind a final cross-split overlap report and human adjudication to the freeze result. A manually completed worksheet plus an unchanged label-level inventory could therefore be structurally complete while the eventual registry remains inconsistent with the registered per-form requirement.

## Decision and required remediation

R75 remains **NOT_READY_FOR_FREEZE / NO DATA GENERATION**. This is an additional reproducibility gate, independent of the 140 sentence-level semantic decisions. Before a candidate can receive `PASS_FREEZE_GATE`, create an additive candidate version that binds the completed semantic and trigger/tag worksheets, copies the reviewed phrase(s) into each exact form's registry record, and binds a generated cross-split trigger-overlap report. The checker must enforce identity and linkage, require explicit human disposition for repeated/cross-split cue overlap (no new numeric cutoff unless separately preregistered), and reject stale/missing report or worksheet hashes. Preserve the current r7 and its blank review packet unchanged. Re-run all registry/source/corpus gates on the new candidate before generation. If the project instead changes the annotation contract, update the audit specification first and regenerate all dependent hash bindings.

No code or hash-bound R75 source document was changed in this audit. It uses only repository source and existing metadata diagnostics; no task rows, labels, model assets, or evaluation data were accessed.

## Reviewed source hashes

| Artifact | SHA-256 |
|---|---|
| `scripts/verify_faustus_r75_template_registry.py` | `d21b8895cfa3c6728850519c0ea2d6b914bc9c4f44769e6d01cf5ecc3f5c14b3` |
| `scripts/verify_faustus_r75_review_intake.py` | `73426552bf90104ee3830f72f25459f30bbcf2baaed374e80f0e65c75837e33b` |
| `scripts/audit_faustus_r75_primary_trigger_overlap.py` | `4abc05d35c37528d36d8c42df7a92775451ac6b6c65c010e7f3e033f864bc6cf` |
| `research/R75_TEMPLATE_REGISTRY_AUDIT_SPEC.md` | `74206d2a486231f276331e02d5bddc782d126787652e4b748225cacfa928b4ca` |
| `research/R75_CANDIDATE_V8_R7_TRIGGER_AUDIT_ADDENDUM.md` | `6e1b16efcc378eed18a784f5ae6314df5f1fb87d529d438e0e08589cbc83cd1c` |
