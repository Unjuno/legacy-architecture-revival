# WHiC train/dev integrity attempt001

Date: 2026-12-10. Status: **PASS_TRAIN_DEV_INTEGRITY_ONLY; MODEL_NOT_FIT; TEST_NOT_ACCESSED.**

## H / T / D / C / U

- **H:** Pinned WHiC train/dev files match the source binding, strict five-field parsing succeeds for every row, and train/dev unordered word-pair overlap can be removed without exposing row content in the result.
- **T:** Retrieved only `train.tsv` and `dev.tsv` from repository commit `d3847c4009874017b39680d942755ebfcd0f6965`; verified file sizes, Git blob SHA-1 and SHA-256; strictly parsed rows; removed all rows for cross-partition unordered pair keys; applied the preregistered exact unique whitespace-token target rule to common A/B/C eligibility. No test file was requested or touched. No fitting/prediction.
- **D:** Both split bindings match exactly, all rows parse as five fields with binary labels, aggregate accounting is complete, and no unordered target pair remains across train/dev after exclusion.
- **C:** This checks train/dev only. It does not audit pair leakage against the sealed test split. The strict target rule excludes a sizable subset; interpreting why without reading data requires a separate source/diagnostic decision.
- **U:** No model, tuning, test, FraCaS, performance, accuracy, coverage claim beyond these exact rules, H1/H2/H3 result, or historical-cause evidence.

## Aggregate results

| Split | Rows | Label 0 | Label 1 | Cross-split overlap rows removed | Exact-target-ineligible rows | Common A/B/C eligible |
|---|---:|---:|---:|---:|---:|---:|
| Train | 15,716 | 12,023 | 3,693 | 6 | 4,235 | 11,475 |
| Dev | 1,704 | 1,421 | 283 | 6 | 481 | 1,217 |

The independent verifier re-read the two authorized files using a separate parser and recomputed nine aggregates per split; all 20 aggregate/integrity checks pass. See `independent_replay.json`. No source row text or IDs were emitted.

One unordered word-pair key crossed train/dev and was excluded from both. The `within_split_repeated_pair_groups` field in `raw_output.json` counts multiple contextual rows per same unordered lexical pair; it does **not** count exact duplicate rows. After removing the cross-split group, no unordered pair key remains shared between train and dev.

File bindings:

| File | Bytes | Git blob SHA-1 | SHA-256 |
|---|---:|---|---|
| train.tsv | 1,521,231 | `a504076cb1a35cebac32ea11bf6bd2984c58bb91` | `4055318b5ee5bde0fb3c240dd7f939840dd0fd88a4c58822242b8cbc47a10972` |
| dev.tsv | 162,799 | `218291676128b058fb5553a89cb4e78d9274d597` | `48718ab116fdc3e47b97e5f0f80ee40086a3af918db022c3f50ad318f1e29186` |

Raw source files stayed outside Git under `/tmp/legacy-whic-train-dev/`. The pinned author repository declares CC BY-SA 4.0; no source text or row IDs are published here. The requested test blob is 538,693 bytes in the repository tree, but it was not fetched, hashed, opened, or parsed.

## Reproduction

After placing only the two pinned source files at the registered `/tmp` paths:

```bash
python -m py_compile experiments/natlog_h1/audit_whic_train_dev_integrity.py
python -m experiments.natlog_h1.audit_whic_train_dev_integrity
```

No modeling is authorized by this result. Any fit requires a separate prospective gate. Overall objective remains **ACTIVE / NOT COMPLETE**.
