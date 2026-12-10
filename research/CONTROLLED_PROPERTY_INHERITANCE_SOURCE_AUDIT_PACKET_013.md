# Controlled property-inheritance source audit packet 013

Status: **superseded as an exact-commit review target by a later code-manifest correction; not reviewed; registered data gate closed.** Packets 005–012 are retained as history. Packet013's 16 code-role hashes remain valid for those code paths, but the whole-study `CODE_SHA256SUMS` was found to contain a stale integrated-runner hash and was corrected in [manifest correction 001](CONTROLLED_PROPERTY_INHERITANCE_CODE_MANIFEST_CORRECTION_001.md). Review Packet013's scope plus this additive correction against a new exact clean commit; do not treat the prior Packet013 target as reviewed or authorized.

After committing this packet and manifest, review the exact clean HEAD; record the full `git rev-parse HEAD` and bind the review to that exact commit and all 16 code-role hashes in [`PACKET_013_SOURCE_SHA256SUMS`](CONTROLLED_PROPERTY_INHERITANCE_SOURCE_AUDIT_PACKET_013_SOURCE_SHA256SUMS). The manifest is standard `sha256sum` format and may be checked from repository root. Recompute all roles against `CODE_ROLE_PATHS` in `scripts/verify_controlled_property_run_manifest.py`. If any role changes after review, the report is stale.

The 16 role hashes currently match packet 007's source-role inventory byte-for-byte; packet 013 makes no change to runner code. The MED/Context-PPDB rights screens, R21d preregistration/results, and model preflight documentation are research artifacts only. Verify code roles against the manifest rather than relying on this statement. No independent reviewer report is present; **this packet is not a review or authorization**. Do not generate registered worlds until an independent reviewer supplies a passing report, the exact commit/hash binding is verified, and the full temporary production-runner/resource gate is complete.

## Review scope

The detailed checklist in [packet 002](CONTROLLED_PROPERTY_INHERITANCE_SOURCE_AUDIT_PACKET_002.md) remains authoritative. Review amendments 001–028 and implementation audits 001–025, with emphasis on:

1. Protocol parity, estimands, thresholds, group/split inventory and H1/H2/H3 independence.
2. Generator, dataset auditor and source-group leakage; no audit-sidecar or oracle leakage.
3. Model routing, feature cache, model identity, training partitions and deterministic seeds.
4. Full-path cost boundaries for parse/encoding, extraction, compile, marker inference, answer, and setup.
5. Integrated runner failure preservation, output ownership, child-route aggregation, RSS accounting, and source/model gates.
6. Independent prediction, extraction, timing, statistical replay and schema-v2 manifest coverage.
7. Confirmation authorization, lane-specific gates, and the 21,600 CPU-second / 12-GiB caps.
8. Exact external model/tokenizer artifacts and dependency, license, and network boundaries.

## Required independent report

The report must include reviewer identity/role, independence and conflict statement, explicit non-authorship, reviewed commit, all 16 checked hashes, findings/dispositions, `data_generation_recommendation`, and `confirmation_gate_retained: true`. Reviewer identity and independence require human process validation; the runner cannot authenticate them. A self-authored or synthetic attestation is not acceptable.

## Current evidence boundary

The code and route fixtures have author-side mechanics coverage, and a data-free profile estimates budget. The production integrated runner has not completed a five-seed end-to-end run, and there is no registered-world outcome or H1/H2/H3 result. A second-person source review and full temporary resource gate remain prerequisites. Overall objective remains ACTIVE / NOT COMPLETE.
