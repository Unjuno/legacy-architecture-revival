# R65 v3 confirmation reproduction commands

Use the committed `/tmp/r65env` CPU environment and the frozen data/checkpoints. Reproduction writes to new paths; the archived authoritative outputs are not overwritten.

```bash
/tmp/r65env/bin/python scripts/evaluate_r65_confirmation_v3.py \
  --confirmation results/r65_neural_to_rule_h2_20261206_r3/confirmation/data/confirmation.jsonl \
  --teacher-dir results/r65_neural_to_rule_h2_20261206_r3/teacher \
  --extraction results/r65_neural_to_rule_h2_20261206_r3/extraction/extracted_rules.json \
  --config experiments/r65_neural_to_rule/configuration_v3.json \
  --output /tmp/r65-v3-confirmation-reproduction/metrics.json \
  --timing-repeats 3

/tmp/r65env/bin/python scripts/bootstrap_r65_student_retention_v3.py \
  --predictions /tmp/r65-v3-confirmation-reproduction/route_predictions.jsonl \
  --output /tmp/r65-v3-confirmation-reproduction/paired_bootstrap.json \
  --seed 65321

/tmp/r65env/bin/python scripts/verify_r65_h2_confirmation_v3.py \
  --confirmation results/r65_neural_to_rule_h2_20261206_r3/confirmation/data/confirmation.jsonl \
  --teacher-dir results/r65_neural_to_rule_h2_20261206_r3/teacher \
  --extraction results/r65_neural_to_rule_h2_20261206_r3/extraction/extracted_rules.json \
  --metrics /tmp/r65-v3-confirmation-reproduction/metrics.json \
  --predictions /tmp/r65-v3-confirmation-reproduction/route_predictions.jsonl \
  --bootstrap /tmp/r65-v3-confirmation-reproduction/paired_bootstrap.json \
  --config experiments/r65_neural_to_rule/configuration_v3.json \
  --report /tmp/r65-v3-confirmation-reproduction/outcome_audit.json
```

The committed isolated-process memory route commands and the exact adjudicator inputs are in `../memory/run_command.txt` and `adjudication.log`. Reproduction values are new measurements; use the archived per-request samples and worker RSS for the registered result.
