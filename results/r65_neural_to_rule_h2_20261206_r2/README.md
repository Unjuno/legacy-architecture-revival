# R65 neural-to-rule H2 — v2 development data audit

**Data audit: PASS. H2: NOT_RUN.** This is a preregistered synthetic graph-to-rule transfer study. It does not test language extraction, H1, H3, or historical failure causes. No teacher has been fit yet.

## Audit results

| Split | Graph clusters | Entities/graph | Queries | TRUE / FALSE | Fact edges/graph |
|---|---:|---:|---:|---:|---:|
| Train | 6,000 | 16–22 (even) | 48,000 | 24,000 / 24,000 | 40–52 |
| Development | 1,200 | 24–38 (even) | 9,600 | 4,800 / 4,800 | 56–84 |

The independent v2 audit reports zero errors: all 16 ordered base-relation pairs map to one consequent, with four pairs per derived predicate; every graph has exactly `2N+8` unique base facts; each derived predicate has one positive and one negative query per cluster; every query label matches an independent one-step closure calculation; training and development entity IDs are disjoint. Positive proof multiplicity ranges from 1–4 in train (mean 1.049) and 1–3 in development (mean 1.024). Confirmation data are not generated.

The v2 configuration, generator, auditor, R-GCN, rule runtime, and fixture were committed before generation in `4f5789889facf9007c7b8e323c39fadef234eeae`. The exact protocol text at generation time is archived as `protocol_v2_as_run.md`, pinned by `protocol_provenance.json`. The earlier v1 odd-node data failure is preserved separately and was not reused. `DATA_SHA256SUMS.txt`, `SOURCE_SHA256SUMS.txt`, and `RESULT_SHA256SUMS.txt` hash the dataset, code/configuration and audit outputs; generated file hashes also appear in `data/data_manifest.json` and `data_audit.json`.

## Next execution

Only after this data/config commit is pushed, fit the three registered teacher seeds:

```bash
python experiments/r65_neural_to_rule/train_teacher.py \
  --config experiments/r65_neural_to_rule/configuration_v2.json \
  --train results/r65_neural_to_rule_h2_20261206_r2/data/train.jsonl \
  --development results/r65_neural_to_rule_h2_20261206_r2/data/development.jsonl \
  --output results/r65_neural_to_rule_h2_20261206_r2/teacher
```

Apply the frozen adequacy gate (≥95% query accuracy for each teacher seed) before extracting a rule table or measuring H2 retention/efficiency. No confirmation split may be generated in this development run.
