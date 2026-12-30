# HDC/R80 archived seed and manifest audit — attempt002

**Status: `PASS_ARCHIVED_LEDGER_AND_MANIFESTS`; NO HDC MODEL REPLAY.** Re-running `scripts/audit_hdc_r80_seed_archives.py` produced byte-identical JSON to attempt001. The R80/FewRel/digit manifest checks passed for 3, 8 and 6 entries. R80 saved ledger still lists six seeds at 0/60 numeric and solver-valid and 1,122 prediction rows / 372 saved QE replays. The source verifier report says all saved gold oracles matched; this audit does not itself rerun ProbLog.

R0 digit source data and `run_02` model artifacts are absent from this checkout, so `scripts/verify_hdc.py` and `scripts/verify_hdc_reproduction.py` could not be rerun from their exact inputs. FewRel source data are also absent. Previously archived R0, FewRel and digit revalidation reports remain the last direct replay evidence; this attempt is archive integrity only. No H1/H2/H3 status changes.

Reproduce from repository root:

```bash
python scripts/audit_hdc_r80_seed_archives.py
```
