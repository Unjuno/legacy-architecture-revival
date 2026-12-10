# WHiC frozen-code replay amendment001

Date: 2026-12-10. Filed after replay attempt002 failed after model fitting because feature hashing preceded archive writing; no model/prediction output was retained. The failure and traceback are preserved at [attempt002](../results/natlog_whic_h1_replay_20261210_attempt002/README.md).

- **H:** After moving feature serialization/hash calculation before output-directory creation, a frozen replay produces outputs identical to attempt001.
- **T:** Re-run the exact train/dev fit and five seeds from the currently committed runner, writing to `/tmp/legacy-whic-train-dev/fit_attempt003/`. Compare all row predictions, split/count aggregates, convergence, iterations, coefficient hashes, metrics and bootstrap against attempt001. Preserve failed attempt002. No model settings, features, rows, thresholds or gates change.
- **D:** Exact row prediction bytes, fit records, dev metrics, bootstrap and source/label counts match attempt001; all heads converge; independent replay passes. Otherwise mark FAIL/UNCERTAIN and preserve the attempt.
- **C:** This is a local same-runtime reproducibility replay, not cross-platform reproduction or independent semantic confirmation. Attempt001 remains retrospective exploratory evidence and does not become preregistered.
- **U:** No H1/H2/H3, semantic label validity, generalization, test behavior, speedup, energy or historical-cause result.

Attempt003 uses the immutable current commit and train/dev only. The test split remains sealed. Overall research ACTIVE / NOT COMPLETE.
