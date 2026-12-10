# R101 teacher depth-adequacy pilot 002 — independent source review packet

Status: **REVIEW REQUEST MATERIAL; NO ATTESTATION RECEIVED; NO TASK DATA GENERATED.** This packet defines the exact source scope and review questions for an independent reviewer. It does not approve the code, attest to review, or authorize any data generation.

Author-side source audit updates (2026-12-10): [Addendum001](R101_TEACHER_DEPTH_PILOT_002_SOURCE_AUDIT_ADDENDUM_001_20261210.md) records and corrects an undefined `closure_map` in the independent label auditor and an output-to-input binding gap in the score replay. [Addendum002](R101_TEACHER_DEPTH_PILOT_002_SOURCE_AUDIT_ADDENDUM_002_20261210.md) records and corrects missing per-artifact manifest hash verification and source inventory checks in replay. [Addendum003](R101_TEACHER_DEPTH_PILOT_002_SOURCE_AUDIT_ADDENDUM_003_20261210.md) records and corrects a NaN stored-metric comparison bypass. Review the corrected current source commit; these addenda are not independent attestations.

## Review target and binding

Review the clean repository commit containing this packet and all source files listed below. Record its full Git commit SHA before review and bind the response to that exact SHA. The source freeze produced by `scripts/freeze_r101_teacher_pilot002.py` must report the same commit and file hashes. If any frozen file or commit changes after review, the attestation is stale and the changed source requires a new review.

The freeze script is authoritative for the exact file set; this packet lists its current 28 paths for convenience. Do not treat code comments, prior author-side audits, synthetic fixtures, or earlier pilot attempts as the independent review.

## Scope and claim boundary

Pilot 002 is a synthetic, attention-free relational teacher adequacy pilot on three fixed linear rule programs. It tests held-out query accuracy by supported head/proof-depth and exact recovery of the ordered relation-pair rule table. It has no text input, learned language-to-structure step, high-performance teacher, H1/H2/H3 comparison, confirmation split, or architecture-efficiency claim. Even a pilot pass only permits drafting a separate H2/H3 preregistration.

The review should assess whether the frozen implementation faithfully and safely realizes the registered pilot, its target semantics, its source/data boundaries, and its resource controls. It should not certify the scientific result in advance.

## Review checklist

Please inspect the complete registered source set and report blocking and nonblocking findings, with file and line references.

1. **Protocol/code parity:** Confirm the task dimensions, supported head/depth strata, graph/query counts, seeds, model, optimizer, thresholds, bootstrap unit, multiplicity correction, gate, and no-confirmation boundary agree across the preregistration and Amendments 001–011 and the implementation. Flag any silent override or ambiguity that could change the estimand.
2. **Generator and leakage boundary:** Trace `generate_inputs.py` and `mechanics.py`. Check deterministic draw order and continuous PCG64 streams; split/program separation; witness and distractor construction; graph connectivity/disjointness; source-target/query construction; audit-only witness/proof metadata exclusion from model features; and whether the input auditor independently verifies the generated rows before labels are exposed.
3. **Independent target/depth audit:** Trace `label_inputs.py` and `audit_r101_teacher_pilot002_data.py`. Verify closed-world least-fixed-point answers, shortest proof depths, stratum selection, unique absent-query selection, RNG replay, and that the independent auditor does not reuse the labeler's closure/selection implementation in a way that could duplicate an error. Check that targets and program tables are absent from fit-time input features.
4. **Model and fit boundary:** Trace `model.py` and `train.py`. Check for attention-free computation as claimed, correct directed relation-specific message passing, query conditioning, no rule-table or audit-sidecar leakage, deterministic initialization, fit-only gradient updates, development-only checkpoint selection, and exactly the registered program × seed inventory.
5. **Probe and scoring logic:** Trace `score.py` and probe construction in `mechanics.py`. Verify all ordered relation pairs are covered in matched context, labels follow the registered four-head truth table, threshold zero is applied without calibration, and neither probe metadata nor oracle values enter model inputs or scoring corrections.
6. **Replay and integrity:** Trace `replay_r101_teacher_pilot002.py`, the independent mechanics/data auditors, and the freeze/source guard. Check exact row/model/output coverage, hash/commit binding, duplicate/missing/malformed handling, output replay independence, and whether a partial or corrupt run can be misreported as PASS.
7. **Resource and execution gate:** Trace `smoke_r101_teacher_pilot002.py`, the label RNG parity script and execution guide. Verify the full-path microprofile rebuilds graph/query features within timed steps, the CPU cap is applied as registered, generator requires a valid attestation before producing any rows, and no command in the pilot creates confirmation data.
8. **Dependencies and reproducibility:** Check `requirements.txt`, environment assumptions, seed/state handling, commands, and any undocumented network or paid-service dependency. The pilot must run with the authorized local environment and no paid external API or compute.

## Exact frozen source inventory

This list is reproduced from `FILES` in `scripts/freeze_r101_teacher_pilot002.py`:

- `requirements.txt`
- `research/R101_TEACHER_DEPTH_PILOT_002_PREREGISTRATION.md`
- `research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_001.md`
- `research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_002.md`
- `research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_003.md`
- `research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_004.md`
- `research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_005.md`
- `research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_006.md`
- `research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_007.md`
- `research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_008.md`
- `research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_009.md`
- `research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_010.md`
- `research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_011.md`
- `research/R101_TEACHER_DEPTH_PILOT_002_EXECUTION.md`
- `experiments/r101_teacher_pilot002/__init__.py`
- `experiments/r101_teacher_pilot002/mechanics.py`
- `experiments/r101_teacher_pilot002/model.py`
- `experiments/r101_teacher_pilot002/generate_inputs.py`
- `experiments/r101_teacher_pilot002/label_inputs.py`
- `experiments/r101_teacher_pilot002/train.py`
- `experiments/r101_teacher_pilot002/score.py`
- `experiments/r101_teacher_pilot002/source_guard.py`
- `scripts/audit_r101_teacher_pilot002_mechanics.py`
- `scripts/audit_r101_teacher_pilot002_data.py`
- `scripts/smoke_r101_teacher_pilot002.py`
- `scripts/test_r101_teacher_pilot002_label_rng.py`
- `scripts/freeze_r101_teacher_pilot002.py`
- `scripts/replay_r101_teacher_pilot002.py`

The current freeze script declares 28 files.

## Required reviewer response

Provide a review record containing:

- reviewer name/identity, affiliation or role, and a short explanation establishing independence from the candidate's authorship and implementation;
- date and review URL/permalink;
- full `reviewed_commit` SHA;
- `study_id`: `R101_TEACHER_DEPTH_PILOT_002`;
- `scope`: `R101_PILOT002_SOURCE_ONLY`;
- `decision`: `PASS_NO_BLOCKING_FINDINGS` or a non-pass decision;
- `blocking_findings_resolved`: `true` only after the reviewer confirms every blocking issue has been resolved on that same commit;
- findings with file/line references and resolution evidence, or an explicit statement that no blocking findings remain.

The workflow operator—not the reviewer—may serialize a completed review into the JSON shape required by Amendment 009, preserving the reviewer response verbatim alongside it. A synthetic fixture or self-authored attestation is not acceptable. The attestation is a provenance record, not cryptographic identity proof; reviewer identity and conflict/independence must be checked separately.

## After review

A matching passing attestation permits only the registered pilot's input-generation step. First run the freeze and require exact commit equality, then use a new empty attempt directory for inputs, independently audit inputs, and generate labels only after that audit passes. The independent label audit must pass before fitting. Score the registered development and probe cells once and independently replay the outputs. Preserve partial failures. Do not generate confirmation data; this pilot has none.

Until an independent exact-commit review is received and validated, the correct status is `NOT_RUN_SOURCE_REVIEW_PENDING` and the data-generation gate remains closed.
