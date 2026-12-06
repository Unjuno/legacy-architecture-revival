# R65 v3 H2 confirmation — data audit

**Confirmation data audit: PASS. Model/student scoring: NOT_RUN.** This split was generated only after the frozen confirmation protocol and all evaluators/auditors were committed in `81e6b83`. No confirmation predictions, model selection, or training has occurred.

## Split and independent checks

- 4,800 fresh graph clusters, confirmation data seed 6533; entity counts 40–62 (even), 244,548 unique entity IDs.
- 38,400 queries: 19,200 TRUE and 19,200 FALSE, with one positive and one negative query for each derived relation in each cluster.
- Fact edges per cluster: 88–132; exact `2N+8` count and unique non-self facts.
- Labels match an independent direct two-edge closure calculation; all 16 relation pairs and balanced consequents are present.
- Confirmation entity IDs have zero overlap with the committed v3 training/development splits.
- Oracle table digest matches the v3 hidden rule; the teacher/student have not loaded it. O/audit may use it.
- Independent auditor: `PASS`, zero errors. Full report and command log are below; confirmation remains unscored.

## Reproduction

```bash
python experiments/r65_neural_to_rule/generate_confirmation_v3.py \
  --stage confirmation \
  --output results/r65_neural_to_rule_h2_20261206_r3/confirmation/data
python scripts/verify_r65_confirmation_v3.py \
  --data-dir results/r65_neural_to_rule_h2_20261206_r3/confirmation/data \
  --prior-data results/r65_neural_to_rule_h2_20261206_r3/data \
  --report results/r65_neural_to_rule_h2_20261206_r3/confirmation/data_audit.json
```

The frozen score and decision rules are in [`research/R65_V3_CONFIRMATION_PROTOCOL.md`](../../../research/R65_V3_CONFIRMATION_PROTOCOL.md). Data hashes, source hashes and the audit report are archived with this file. Commit the audited confirmation data before scoring the frozen checkpoints and tables once.
