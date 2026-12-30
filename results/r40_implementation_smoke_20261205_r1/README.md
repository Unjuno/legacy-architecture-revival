# R40 synthetic implementation smoke

**PASS_SYNTHETIC_IMPLEMENTATION_SMOKE.** Project-authored examples only; no bAbI train/validation/test split was opened. This verifies event-student fit/parse on seen fixtures, direct-MLP fit/predict/serialization, query support isolation and future-fact exclusion. It is not task performance or H1/H2/H3 evidence. Captured optimizer warnings and convergence counts are preserved in `report.json`.

Reproduce from the repository root with `python scripts/smoke_r40_implementations.py`; verify with `sha256sum -c SHA256SUMS` from this directory.
