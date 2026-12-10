# Controlled property-inheritance code manifest correction 001

Date: 2026-12-10. Status: **author-side integrity correction; independent review still required; registered data gate remains closed.**

## Finding

At clean HEAD `d6b56b8abd3b891cd622c853a17c344011b285e8`, the SHA-256 check of every line in `experiments/controlled_property_inheritance/CODE_SHA256SUMS` found one mismatch: `scripts/run_controlled_property_inheritance.py`. The manifest expected `dd0fd9a076dda1546fc45f0b2ff03ccf1dea27d565a4915d6eb4ae473bdd7277`, the pre-integration version. The current file hash was `1e3c52caf51c9b1434586dda7028478a267669b05ca9c2a00a18655963adde11`.

This was a stale manifest entry, not an uncommitted working-tree edit. Git history shows the file changed after the manifest was frozen: integration commit `558dab9`, followed by implementation commits including `2848c52` (streamed route aggregation) and `bd8651a` (output ownership/failure preservation). The exact final hash binds the current committed file.

The separate Packet013 16-role source manifest passed all 16 entries at the same HEAD; it does not include the top-level code checksum manifest itself and therefore did not detect this stale whole-study inventory. Neither manifest check is an independent review.

## Correction and gate impact

Updated only the stale checksum line to the current file hash. This is an additive integrity repair; no runner code, preregistration threshold, task data, or result was changed. The old manifest and source history remain available in Git history. Because the manifest changed, Packet013's claimed exact-commit target is now stale for review purposes: an independent reviewer must review the new clean commit and recheck its 16 role hashes and complete code inventory. Do not append an attestation or generate registered data based on the prior commit.

## H / T / D / C / U

- **H:** Correcting the stale checksum will make the whole-study source inventory verify against the frozen code files.
- **T:** Run `sha256sum -c experiments/controlled_property_inheritance/CODE_SHA256SUMS` and `sha256sum -c research/CONTROLLED_PROPERTY_INHERITANCE_SOURCE_AUDIT_PACKET_013_SOURCE_SHA256SUMS` from repository root; inspect clean Git history/status and record the exact post-correction commit for the independent review target.
- **D:** `PASS_MANIFEST_INTEGRITY_ONLY` if every line in both manifests verifies at the exact clean commit; otherwise `FAIL` and preserve the mismatch. This status does not clear the independent-review or resource gate.
- **C:** Matching hashes prove byte identity to recorded source, not that the code is correct, safe, or independently reviewed.
- **U:** The independent review has not happened; no integrated temporary production/resource run or registered task outcome is established here.

Overall goal remains **ACTIVE / NOT COMPLETE**.

## Resource-gate freshness note

The earlier full synthetic remaining-path projection (`attempt005`, 2026-12-08) predates later integrated-runner changes for streamed aggregation and output-directory ownership. Those changes each have bounded mechanics records but no complete integrated full-run resource profile. Therefore the old 17,525.7 CPU-second estimate remains valid only for its archived source/workload snapshot; it is not a current integrated-runner go/no-go result. Any new complete resource gate must itself be frozen before execution, use a new profile-only seed and temporary outputs, bind the exact updated runner and all child routes, verify cleanup/no registered outcomes, and report wall time, process CPU, parent/child peak RSS, and the amended 21,600 CPU-second / 12-GiB limits. The study protocol requires the independent exact-commit source review before that integrated run; do not run the production orchestrator or generate registered worlds in advance.
