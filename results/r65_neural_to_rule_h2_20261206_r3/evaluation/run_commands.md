# R65 v3 development evaluation commands

Run inside the repository root with the pinned `/tmp/r65env` environment. Teacher fit was completed before the output-archive utilities were created; replay/extraction/evaluation scripts do not refit weights.

```bash
/tmp/r65env/bin/python experiments/r65_neural_to_rule/train_teacher_v3.py \
  --config experiments/r65_neural_to_rule/configuration_v3.json \
  --train results/r65_neural_to_rule_h2_20261206_r3/data/train.jsonl \
  --development results/r65_neural_to_rule_h2_20261206_r3/data/development.jsonl \
  --output /tmp/r65-v3-teacher-reproduction

/tmp/r65env/bin/python scripts/archive_r65_teacher_predictions_v3.py \
  --development results/r65_neural_to_rule_h2_20261206_r3/data/development.jsonl \
  --teacher-dir results/r65_neural_to_rule_h2_20261206_r3/teacher \
  --config experiments/r65_neural_to_rule/configuration_v3.json \
  --output /tmp/r65-v3-prediction-replay

/tmp/r65env/bin/python scripts/verify_r65_teacher_replay_v3.py \
  --development results/r65_neural_to_rule_h2_20261206_r3/data/development.jsonl \
  --teacher-dir results/r65_neural_to_rule_h2_20261206_r3/teacher \
  --archive /tmp/r65-v3-prediction-replay \
  --config experiments/r65_neural_to_rule/configuration_v3.json \
  --report /tmp/r65-v3-teacher-replay-audit.json

/tmp/r65env/bin/python scripts/bootstrap_r65_teacher_adequacy_v3.py \
  --training-report results/r65_neural_to_rule_h2_20261206_r3/teacher/teacher_training.json \
  --seed 65321 \
  --output /tmp/r65-v3-teacher-bootstrap.json

/tmp/r65env/bin/python scripts/extract_r65_rules_v3.py \
  --teacher-dir results/r65_neural_to_rule_h2_20261206_r3/teacher \
  --config experiments/r65_neural_to_rule/configuration_v3.json \
  --output /tmp/r65-v3-extraction

/tmp/r65env/bin/python scripts/evaluate_r65_rules_v3.py \
  --development results/r65_neural_to_rule_h2_20261206_r3/data/development.jsonl \
  --teacher-dir results/r65_neural_to_rule_h2_20261206_r3/teacher \
  --extraction results/r65_neural_to_rule_h2_20261206_r3/extraction/extracted_rules.json \
  --config experiments/r65_neural_to_rule/configuration_v3.json \
  --output /tmp/r65-v3-development-metrics.json \
  --timing-repeats 3
```

Separate retention bootstrap and independent evaluation audit:

```bash
/tmp/r65env/bin/python scripts/bootstrap_r65_student_retention_v3.py \
  --predictions results/r65_neural_to_rule_h2_20261206_r3/evaluation/route_predictions.jsonl \
  --output /tmp/r65-v3-retention-bootstrap.json \
  --seed 65321

/tmp/r65env/bin/python scripts/verify_r65_h2_evaluation_v3.py \
  --development results/r65_neural_to_rule_h2_20261206_r3/data/development.jsonl \
  --teacher-dir results/r65_neural_to_rule_h2_20261206_r3/teacher \
  --extraction results/r65_neural_to_rule_h2_20261206_r3/extraction/extracted_rules.json \
  --metrics results/r65_neural_to_rule_h2_20261206_r3/evaluation/development_metrics.json \
  --predictions results/r65_neural_to_rule_h2_20261206_r3/evaluation/route_predictions.jsonl \
  --bootstrap results/r65_neural_to_rule_h2_20261206_r3/evaluation/paired_retention_bootstrap.json \
  --config experiments/r65_neural_to_rule/configuration_v3.json \
  --report /tmp/r65-v3-evaluation-audit.json
```

For exact audit results, compare replay against the archived outputs. Timing values are descriptive and host-specific; repeating them creates a separate measurement, not a replacement for the archived run.
