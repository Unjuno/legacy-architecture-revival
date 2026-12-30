# R101 pilot 002 author-side source audit addendum 002

Date: 2026-12-10. Status: **ADDITIONAL REPLAY-PROVENANCE DEFECT FOUND AND CORRECTED; INDEPENDENT SOURCE REVIEW REQUIRED; NO PILOT-002 DATA GENERATED.** This is an author-side static audit, not an independent review or experiment result.

## Finding and correction

Follow-up tracing found that the replay verified the score report's hashes of `input_manifest.json` and `label_manifest.json`, but did not verify the development input, graph-audit, program, request, target, or query-audit files against the SHA-256 entries inside those manifests. The scorer and replay could therefore both consume a changed source file while the top-level manifests remained unchanged, and a replay would not itself detect that source-artifact mutation.

The replay now selects the registered development entries for each program seed, checks every listed input/program/label artifact against its manifest SHA-256, and reads requests/targets/query strata using the paths in the label manifest. It also requires 800 unique graph IDs in each source set and 20 unique query IDs per graph before replaying predictions. A mismatch is recorded as a replay error; it cannot be counted as valid source-backed coverage.

## H / T / D / C / U

- **H:** Development replay verifies its source rows are exactly the artifacts committed by the input and label manifests before using them to judge predictions.
- **T:** Trace replay's source selection and integrity checks statically; inspect changed control flow and bind the correction to a fresh exact-commit source review.
- **D:** Static inspection shows hash checks for each manifest-listed development artifact and explicit graph/query inventory checks. No pilot data or execution was performed, and no behavioral outcome is claimed.
- **C:** The score report and the replay still share the same frozen source artifacts; integrity hashes establish byte identity, not semantic correctness. A future independent reviewer may identify additional omissions or malformed-manifest cases.
- **U:** No label correctness, teacher adequacy, H1/H2/H3, performance, or resource outcome was evaluated. R101 remains `NOT_RUN_SOURCE_REVIEW_PENDING`.

## Review continuation

Review the complete 28-file source inventory at the corrected exact commit, including this replay change. Earlier review packets and any prior attestation are stale. No pilot rows may be generated until an independent passing exact-commit review is received and separately verified.
