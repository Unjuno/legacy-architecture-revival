# R56 QUITE sentinel-aware group feasibility

Status: **TRAIN-ONLY DESIGN CHECK BEFORE PREDICTIVE EVALUATION.** R51 remains FAIL under its original rule that every answer be in `[0,1]`. R55 shows that all ten repeated negative values in the inspected train groups correspond to `InconsistentEvidenceError` on the complete published ProbLog model. R56 does not overwrite R51: it asks whether a future parser/executor study is feasible when such queries are represented as `undefined_posterior` and evaluated as a separate outcome, never coerced to a numeric probability.

## Frozen group assignment

- **Fit:** ALARM, ASIA, CHILD, INSURANCE, MUNIN.
- **Development validation:** HAILFINDER.
- **Excluded from this development split:** SACHS and WATER; their train payloads were used only in R51/R52/R53/R55 data diagnostics and are not reused as fit or validation here.
- **Reserved custom test, unopened:** DIABETES and HEPAR2, official-train rows only after a separate freeze. Do not request their payloads in R56.

The split was chosen using train-only aggregate feasibility counts before any predictive model fitting. It is exploratory/developmental, not confirmatory. The custom test remains source-network disjoint from fit and validation. The official metadata's cross-partition network overlap remains a dataset limitation.

## H/T/D/C/U

- **H:** After treating only the R55-confirmed zero-evidence sentinel cases as `undefined_posterior`, the frozen fit and development-validation groups retain enough numeric premises and answerable QE questions for parser development, with all remaining probability labels in `[0,1]` and structure aligned to ProbLog.
- **T:** Derive group counts from archived R51, R52, R53 and R55 aggregate profiles only; verify their SHA256SUMS. Do not fetch data or revisit per-example labels. Count all QE parse targets separately from numeric-answerable questions; undefined posterior cases remain a separate class/status.
- **D:** PASS feasibility if fit has ≥150 numeric premises and ≥100 answerable QE cases, validation has ≥30 numeric premises and ≥25 answerable QE cases, premise/QE block alignments remain 100%, all out-of-range values equal R55-confirmed inconsistent-evidence cases, and those are excluded from numeric posterior accuracy while counted separately. Otherwise mark FAIL.
- **C:** Count feasibility is not predictive performance, model adequacy, statistical power, external validity, cost reduction, or proof that the undocumented negative code is the intended public contract. Split selection uses aggregate train counts and remains exploratory.
- **U:** Whether a compact parser can generalize to an unseen BN's vocabulary/structure; whether attention-free extraction can retain performance; whether DIABETES/HEPAR2 have enough custom-test cases; hardware/runtime results.

No models, predictions, official validation/test, reserved custom-test payloads, external services or paid compute. After R56, a separate frozen experiment must define H1/H2/H3 independently and compare full end-to-end costs. Do not call R56 an architecture result.
