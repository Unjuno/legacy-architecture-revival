# R75 review-intake enumeration check, attempt 001

Date: 2026-12-08 UTC  
Status: `PASS_MECHANICS_ONLY`; R75 semantic review gate remains **OPEN / NOT SATISFIED**.

## H / T / D / C / U

- **H:** The intake verifier should accept explicitly allowed `YES`/`NO` values for binary semantic fields and reject arbitrary nonempty strings; its structural-completeness status must not be granted for invalid enumerations.
- **T:** Run the existing intake smoke with temporary completed-looking synthetic CSVs, a positive path, and one malformed value (`MAYBE`) in each binary field.
- **D:** PASS if the valid synthetic case is structurally complete while preserving the non-approval caveat, and both malformed cases are rejected. The test must not write or modify the real review workbooks.
- **C:** This only checks response encoding. It cannot determine semantic truth, naturalness, reviewer independence, conflict status, or whether a real response is honest.
- **U:** No real reviewer data were received or created. It does not validate the external human gate or open data generation.

## Result

`python scripts/smoke_faustus_r75_review_intake.py` passed three temporary cases: one valid-shape mechanics case and two invalid-enumeration rejections. The verifier now normalizes case and accepts only `YES` or `NO` for `edge_direction_correct` and `extra_edge_present`; invalid answers appear in `invalid_binary_answers`. Temporary inputs were deleted by the smoke harness. The report and source hashes are archived here. This is a data-free software-integrity check, not a human semantic review.

The R75 review gate is unchanged: 140 independent row decisions and an additional trigger/tag worksheet remain outstanding. H1/H2/H3 are not advanced by this check.
