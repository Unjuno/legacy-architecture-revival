# R65 v3 query-marked teacher — data audit

**Data audit: PASS. Teacher adequacy: NOT RUN. H2: NOT RUN.** The v3 data were generated only after preregistration commit `d4f6e72`. V3 tests teacher adequacy with query-conditioned endpoint markers; it is not evidence for H1/H2/H3 or historical causes. V2 is closed and was not reused.

## Data and independent audit

| Split | Graph clusters | Entities / graph | Queries | TRUE / FALSE | Fact edges / graph |
|---|---:|---:|---:|---:|---:|
| Train | 6,000 | 16–22 (even) | 48,000 | 24,000 / 24,000 | 40–52 |
| Development | 1,200 | 24–38 (even) | 9,600 | 4,800 / 4,800 | 56–84 |

The independent auditor reports zero errors. It checks exact `2N+8` unique facts, all 16 ordered body-relation pairs and four balanced heads, one positive/negative query for each derived relation per cluster, labels against an independent one-step closure, split entity isolation, fresh v3 entity namespace, seeded generation, and source/data hashes. Training positive-path multiplicity is 1–4 (mean 1.051); development is 1–3 (mean 1.033). Confirmation data were not generated.

The train and development files, oracle diagnostic table, config, generator, auditor and protocol snapshot are immutable for this run. The oracle table is only for the auditor/ideal diagnostic; trainer inputs are train/dev only. Data audit passed before any teacher fitting.

## Reproduction

```bash
python experiments/r65_neural_to_rule/generate_data_v3.py \
  --stage development \
  --output results/r65_neural_to_rule_h2_20261206_r3/data
python scripts/verify_r65_data_v3.py \
  --data-dir results/r65_neural_to_rule_h2_20261206_r3/data \
  --report results/r65_neural_to_rule_h2_20261206_r3/data_audit.json
```

Fit the frozen v3 teacher only after reviewing this audit. The registered adequacy gate requires at least 95% exact development query accuracy for every seed 41/53/67. If it fails, do not extract student rules, measure speed, or generate confirmation. V3 runtime comparison is not yet run.
