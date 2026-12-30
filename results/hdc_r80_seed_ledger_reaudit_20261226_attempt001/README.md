# HDC/R80 saved-ledger cross-audit — attempt001

Status: **PASS_ARCHIVED_LEDGER_AND_MANIFESTS; NO_MODEL_OR_SOLVER_REPLAY.** This runs the existing `scripts/audit_hdc_r80_seed_archives.py` and preserves its complete JSON output plus environment and script hash. It is distinct from both the prior actual ProbLog replay and the current R80 exact-input availability check.

## H / T / D / C / U

- **H:** The previously saved six-seed R80 independent-verification ledger and the R80/FewRel/digit re-verification manifests remain internally consistent.
- **T:** Run the standard cross-audit from repository root without loading models, data rows, or ProbLog. Verify the six R80 seed summaries and all listed files in the R80, FewRel-train, and digit re-verification manifests.
- **D:** **PASS.** The R80 ledger contains the complete A/B × {17, 23, 41} grid; all six rows remain 0/60 numeric correct, 0/60 solver-valid, and 0.0 exact-program match. The saved source-verifier ledger reports 1,122 prediction rows and 372 ProbLog QE replays with exact gold-oracle agreement; confirmation remains unscored. Manifest checks pass: R80 3 entries, FewRel 8 entries, digits 6 entries.
- **C:** This validates the previously saved verification ledger and artifact hashes only. It does not independently recompute solver answers or reproduce model generation. A consistent saved report could still have a shared upstream mistake.
- **U:** The exact R80 train/dev manifest and JSONL are absent from this Git tree and ProbLog 2.3.0 is unavailable in the current runtime. No task rows were parsed or scored in this attempt. H1 remains failed for the frozen development candidate; H2/H3 and historical cause remain untested/unestablished.

## Reproduction

```bash
python scripts/audit_hdc_r80_seed_archives.py
```

`audit.json` is the complete stdout; `stderr.txt` and `environment.json` preserve process status, current commit, platform, Python version, source-script SHA-256, and output hash. Overall objective remains **ACTIVE / NOT COMPLETE**.
