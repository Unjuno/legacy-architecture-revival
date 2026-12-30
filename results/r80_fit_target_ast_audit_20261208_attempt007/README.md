# R80 fit target AST audit attempt 007 (2026-12-08)

Status: **FIT_ONLY_AST_DESCRIPTIVE**. The pinned ProbLog 2.3.0 parser accepts all 583 already-used fit targets. The attempt inventories the AST and probability surface, including row identity for the one annotated-disjunction group whose weight sum is above one. It reads no development/confirmation/test/prediction/model files.

It reproduces attempt005's corrected structural counts: 430 premise rows with 405 conditional roots; 291 AD groups and 1,131 outcomes; 944 conditional body literals; 153 QE rows with 391 evidence facts and 153 queries. The predicate signatures span arities 0–2; source probability literals use one through six decimal places, and 44 use six. The 291 AD residual values include 286 groups with zero residual, two with `0.000003`, two with `0.009899`, and one negative residual `-0.45` (weight sum 1.45).

The single row is ALARM/alarm0 premise 17. A separate [source-pair audit](../r80_fit_label_anomaly_20261208_attempt001/README.md) verified the official JSON and ProbLog files against pinned manifest hashes and found text “ZERO in 5 cases” versus target `pressure(zero)=0.5`. The phrase “LOW or NORMAL in 25 cases” remains ambiguous. This indicates one likely source annotation inconsistency; it does not establish a cause for R80's parser failure or invalidate all fit rows.

Attempts 001–003 had AST traversal/counting defects, 004 failed before output, 005 has the corrected structural inventory, and 006 added probability mass/precision without row linkage. Preserve them all; cite 007 for the current combined inventory. Reproduction and hashes are in this directory. Overall objective remains **ACTIVE / NOT COMPLETE**.
