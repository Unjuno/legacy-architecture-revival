# HDC and R80 seed-ledger cross-audit r1

Date: 2026-12-08

## Scope and result

`PASS_ARCHIVE_AND_SEED_LEDGER`. This audit independently checks the saved verifier ledger for R80's six completed development model/seed runs and verifies the SHA-256 manifests for the fresh R80, FewRel HDC, and digit HDC re-verification archives. It does not retrain models, reload benchmark data, or claim a second scientific replication.

The six R80 rows are the Cartesian product of `A_random_t5` / `B_pretrained_flan_t5` and seeds 17, 23, 41. Each row has 60 answerable queries, 0 numeric answer accuracy, 0 solver-valid predictions, and 0 exact generated-program match. Overall the saved prediction replay covers 1,122 rows and 372 ProbLog query executions, with exact gold-oracle replay. Confirmation was not scored. Thus the registered pretrained route fails the 95% development solver-validity adequacy gate; H1 confirmation is NOT_RUN and H2/H3 remain NOT_TESTED. This is evidence about this task and setup, not a general rejection of the architecture family.

Manifest checks: R80 replay archive 3/3; FewRel HDC archive 8/8; digit HDC archive 6/6. All entries pass. The earlier FewRel audit records R22–R25 train-only outcomes and the R0 audit records 21 method/seed rows plus exact reproduction of 9,450 predictions. Those task-specific interpretations remain in their respective reports; this ledger does not recompute them.

## Reproduction

From repository root:

```bash
python scripts/audit_hdc_r80_seed_archives.py > results/hdc_r80_seed_ledger_audit_20261208_r1/ledger_audit.json
sha256sum -c results/hdc_r80_seed_ledger_audit_20261208_r1/SHA256SUMS
```

The cross-audit logic and exact machine-readable seed table are archived as [`audit_hdc_r80_seed_archives.py`](../../scripts/audit_hdc_r80_seed_archives.py) and [`ledger_audit.json`](ledger_audit.json). `SOURCE_SHA256SUMS` binds the audit script and three verifier ledgers. `SHA256SUMS` binds this report and result artifact. Earlier replays are preserved, not overwritten.

## Limits

This is an audit of archived independent-verifier outputs and their byte integrity. It does not rerun the R80 verifier against the original predictions, remeasure speed/memory/energy, access confirmation, establish natural-language semantic quality, or test H1/H2/H3 beyond R80's frozen development adequacy decision and the HDC reports' own scopes.
