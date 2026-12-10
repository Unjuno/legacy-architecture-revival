# HDC and R80 deterministic verifier rerun — attempt002

Date: 2026-12-10. Status: **PASS_ARCHIVED_VERIFIER_REPLAY; NO_FITS; NO_NEW_BENCHMARK_INFERENCE.**

## Commands and outcomes

- `python scripts/verify_hdc.py results/hdc_digits_pilot` — exit 0; raw stdout is in [`r0_pilot_verifier.txt`](r0_pilot_verifier.txt).
- `python scripts/verify_hdc_reproduction.py --historical results/hdc_digits_pilot --run results/hdc_digits_reproduction_20261204/run_02` — exit 0; raw stdout is in [`r0_exact_reproduction_verifier.txt`](r0_exact_reproduction_verifier.txt).
- `python scripts/audit_hdc_r80_seed_archives.py` — exit 0; raw stdout is in [`r80_seed_ledger_audit.txt`](r80_seed_ledger_audit.txt).

## Reading the result

The R0 verifier validated the archive consistency of 21 rows, three seeds, 450 fixed test examples and 9,450 predictions. The exact-reproduction verifier confirmed all 9,450 clean predictions and 21 method/seed rows match the historical pilot. This is a re-run of verifier code over archived outputs, not a new fit or fresh split. Its timing summary reads the saved reproduction measurement.

The R80 ledger auditor returned PASS for six method/seed development runs, each with 0/60 numeric answers and 0/60 solver-valid outputs. It reports exact saved-oracle replay over 1,122 prediction rows and 372 ProbLog executions; confirmation was not scored. This cross-audits saved verifier reports, not raw model outputs or another model execution.

No model was trained, no benchmark rows were newly read, and no held-out split was accessed. The FewRel payload is absent, so source-level R22–R25 replay remains unavailable. Nothing here upgrades H1/H2/H3 or proves an HDC-family limit.

## Integrity and reproduction

Run the same three commands from the repository root. `SOURCE_SHA256SUMS` binds the verifier scripts and historical R0 runner; `SHA256SUMS` binds this report and all raw command outputs. Overall research remains ACTIVE / NOT COMPLETE.
