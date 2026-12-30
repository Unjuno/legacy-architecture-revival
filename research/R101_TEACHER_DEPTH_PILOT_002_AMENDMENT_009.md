# R101 teacher depth-adequacy pilot 002 — Amendment 009

Registered before any pilot-002 task rows or labels are generated. This amendment makes the existing independent-source-review prerequisite machine-checkable; it does not change the task, model, data seeds, metrics, or pass criteria. H1/H2/H3 remain NOT_RUN.

## Required review attestation

The input-only generator must require `--review-attestation`. The JSON attestation must bind `reviewed_commit` to the exact commit in `code_freeze.json` and state `study_id=R101_TEACHER_DEPTH_PILOT_002`, `decision=PASS_NO_BLOCKING_FINDINGS`, `scope=R101_PILOT002_SOURCE_ONLY`, and `blocking_findings_resolved=true`. It must include a reviewer identity, timestamp, and GitHub review/comment URL. The generator must copy the attestation into the data archive and record its SHA-256 in `input_manifest.json`. The independent pre-label auditor checks the hash, fields, and frozen-commit binding before accepting any rows.

This attestation is an auditable record of the external source review, not a cryptographic proof of reviewer identity. The workflow operator must create it only after a completed independent review of the exact frozen commit and resolution of all blocking findings. A code change after review invalidates the attestation and requires a new freeze and review. No task-data generation is authorized by this amendment alone.
