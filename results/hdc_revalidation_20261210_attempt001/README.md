# HDC and R80 archive revalidation — attempt 001

Date: 2026-12-10. Status: **PASS_ARCHIVED_LEDGER_RECHECK; NO_NEW_HDC_FITS; NO_NEW_R80_FITS**.

## Replayed checks

- R0 digit pilot consistency verifier: 21 model/seed rows across three seeds; 450 fixed test labels and 9,450 clean predictions pass.
- R0 exact reproduction verifier: all 21 rows and 9,450 predictions in the stored `run_02` artifact match the historical pilot exactly. The verifier's printed latency values come from saved measurements; they are not new runtime results.
- Cross-audit `scripts/audit_hdc_r80_seed_archives.py`: byte-identical output to the archived 2026-12-08 ledger report. All six R80 model/seed entries remain 0/60 numeric accuracy and 0/60 solver-valid; 1,122 prediction rows and 372 ProbLog query replays match the saved independent oracle report, with confirmation unscored. R80's earlier full-verifier schema failure remains preserved and was corrected by its schema-v2 verifier; this attempt does not erase or repeat that history.
- SHA-256 manifests pass for the R57 audit, HDC/R80 ledger, FewRel train re-verification, and digit re-verification archives.

## Boundaries

No model was fitted, no benchmark split was reopened, and no held-out predictions or measurements were created. The exact FewRel train source `/tmp/fewrel_train_wiki.json` is absent in this workspace, so the archived R22–R25 independent train replays were not rerun against source rows; their reports and source receipts were integrity-checked only. This is archive consistency, not an independent scientific replication. Do not generalize R0/R22–R25/R80 outcomes beyond their registered tasks and routes.

Reproduction from repository root:

```sh
python scripts/verify_hdc.py results/hdc_digits_pilot
python scripts/verify_hdc_reproduction.py --historical results/hdc_digits_pilot --run results/hdc_digits_reproduction_20261204/run_02
python scripts/audit_hdc_r80_seed_archives.py
sha256sum -c results/hdc_r80_seed_ledger_audit_20261208_r1/SHA256SUMS
sha256sum -c results/hdc_r80_seed_ledger_audit_20261208_r1/SOURCE_SHA256SUMS
sha256sum -c results/hdc_fewrel_train_reverification_20261208_r1/SHA256SUMS
sha256sum -c results/hdc_digit_archive_reverification_20261208_r1/SHA256SUMS
```

No H1/H2/H3 or historical-cause result is added. Overall objective remains **ACTIVE / NOT COMPLETE**.
