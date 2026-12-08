# R80 fit source-pair anomaly attempt 001 (2026-12-08)

Status: **FIT_SOURCE_PAIR_DISCREPANCY**. A single already-used fit row contains a strong text/target inconsistency. The official JSON and ProbLog source files were fetched from the pinned upstream commit and their SHA-256 values match the R80 fit archive manifest exactly.

For ALARM / `alarm0` / premise index 17, the sentence says pressure is HIGH in 45 out of 100 cases, LOW or NORMAL in 25 cases, and ZERO in 5 cases. The official target assigns `pressure(high)=0.45`, `pressure(low)=0.25`, `pressure(normal)=0.25`, but `pressure(zero)=0.5`. The target outcome probabilities sum to 1.45. The phrase “LOW or NORMAL in 25 cases” is ambiguous as to whether 25 applies to each state or jointly; the finding does not rely on resolving it. The explicit `ZERO in 5 cases` versus 0.5 target is a tenfold mismatch.

This is one data-label inconsistency in fit, not a cause established for R80's all-zero syntax-validity outcomes, and not a historical architecture claim. The original data and prior results remain unchanged. No model was run or tuned; no development/confirmation/test data were read. The finding does justify a source/target integrity gate before any fresh study uses this task family.

## Reproduction

From the repository root, run `python scripts/audit_r80_fit_label_anomaly.py --output results/r80_fit_label_anomaly_20261208_attemptNNN/audit.json`. By default it fetches only the two pinned ALARM fit files, verifies them against the saved manifest hashes, and checks the exact row. `--skip-network` verifies only the archived fit pair. The script never fetches reserved or held-out groups.

The JSON contains the fit-row excerpt, source commit, exact hashes, and classification. `SHA256SUMS` binds the script and result. Treat this as a targeted anomaly audit, not a corpus-wide label audit.
