# R75 preregistration amendment 006 — bind confirmation gate to audit evidence

Registered 2026-12-07, before any R75 corpus rows or labels are generated. This amendment closes a fail-closed implementation gap found during static audit of the confirmation gate. It does not approve the current candidate registry, alter the benchmark, change outcomes or thresholds, or authorize data generation.

## H / T / D / C / U

- **H:** Confirmation generation and acceptance reject a missing, malformed, failing, stale, or unrelated independent development-audit report, even when a gate contains a syntactically valid 64-character digest.
- **T:** Require the exact development audit report as an explicit input to confirmation generation and confirmation archive verification. Check that the report SHA-256 equals the gate's `independent_audit_sha256`, its status is `INDEPENDENT_CORPUS_AUDIT_PASS`, its stage is `development`, and its `archive_manifest_sha256` equals the development archive's current manifest digest. Retain all existing gate field and artifact digest checks. No optional bypass is allowed.
- **D:** Both generator and verifier reject each of: absent report; digest mismatch; failed audit; wrong stage; stale/unrelated development manifest. A matching passing audit of the bound development archive is necessary to proceed, in addition to all prior registry, manifest, model, code, dependency, and protocol gates.
- **C:** A report can still be fabricated by a malicious operator who controls the committed gate and audit artifact; repository review and immutable commit provenance remain necessary. Hash binding establishes artifact identity, not reviewer independence by itself.
- **U:** This gate-hardening change demonstrates only that the implementation enforces a stronger preregistered artifact-binding rule. It is not evidence of template semantics, model accuracy, H1, H2, H3, or historical failure causes.

## Implementation record

Static review found that both `generate_faustus_r75_data.py` and `verify_faustus_r75_corpus.py` checked only the format of `independent_audit_sha256`; neither loaded the report or matched its digest to the development archive. The generator now requires `--independent-audit` and validates the report against the gate and development manifest. Confirmation archive verification requires the same report and repeats those checks. Development generation behavior and all existing benchmark definitions remain unchanged. No corpus data has been generated.
