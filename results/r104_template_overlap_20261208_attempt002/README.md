# R104 template-overlap audit, attempt 002

Date: 2026-12-08 UTC  
Status: `PASS_NO_EXACT_OR_NEAR_DUPLICATES`; pre-generation lexical gate only.

## H / T / D / C / U

This attempt implements the H/T/D/C/U frozen prospectively in [R104 Amendment 001](../../research/R104_ROLE_AWARE_POOLING_AMENDMENT_001.md): v2 should contain no exact normalized duplicate and no token-set Jaccard ≥0.85; audit the 96 templates against R18/R19/R63 and within R104; pass on zero exact and zero threshold crossings. Token screening cannot establish semantic equivalence, correctness, or naturalness; no experiment was performed.

## Outcome

Manifest v2 SHA-256: `7d9b9d12fa2a3a1aa3d8617c351c26616eb9b2a9938ef445fb274cada597986c`.

Zero exact normalized duplicates. Maximum token-set Jaccard: 0.444444 within R104, 0.428571 vs R18, 0.400000 vs R19, and 0.777778 vs R63; zero pairs meet 0.85. The one v1 threshold crossing is corrected by changing only `derived_from[15]`; v1 and its failed report remain preserved. Full report and source hashes are retained here. No R104 rows, models, or scores exist. This lexical pass does not satisfy the generator/source-freeze/data-integrity prerequisites for fit-only generation.
