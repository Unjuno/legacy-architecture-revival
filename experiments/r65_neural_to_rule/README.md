# R65 neural-to-rule H2 study

The registered question is whether a trained relation-aware GNN's behavior on minimal two-edge probes can be compiled into a 16-row relation-composition table and used by a typed marker-passing runtime. The exact preregistered H2 plan is `research/R65_NEURAL_TO_RULE_KNOWLEDGE_TRANSFER_PLAN.md`; v1 is preserved and v2 is the active data/model configuration.

**Status: v1 FAIL_DATA_AUDIT; v2 DATA_AUDIT_PASS; teacher adequacy FAIL; H2 `NOT_RUN_TEACHER_INADEQUATE`.** The v1 audit failure is preserved under `results/r65_neural_to_rule_h2_20261205_r1/attempt_001/`. V2 uses even entity counts and fresh seeds; its independent audit reports zero errors. The frozen three-seed R-GCN scores 78.792–79.500% dev accuracy, below its registered ≥95% adequacy gate. The 28,800 raw dev query outputs replay independently with zero errors. No rule table was extracted; H2 quality retention and efficiency remain unmeasured. The implementation fixture checks a hand-enumerated two-edge closure, teacher-output-to-table selection, CPU R-GCN forward/backward tensor shapes, and finite gradients.

Run the fixture with:

```bash
python scripts/verify_r65_fixture.py
python scripts/verify_r65_fixture_v2.py
```

The frozen v2 generator/auditor have been run; the complete command is preserved here for reproduction. The train/development data are committed and audited before fitting:

```bash
python experiments/r65_neural_to_rule/generate_data_v2.py \
  --stage development \
  --output results/r65_neural_to_rule_h2_20261206_r2/data

python scripts/verify_r65_data_v2.py \
  --data-dir results/r65_neural_to_rule_h2_20261206_r2/data \
  --report results/r65_neural_to_rule_h2_20261206_r2/data_audit.json
```

The generator intentionally refuses the `confirmation` stage. V2 data passed audit and were committed before teacher fitting.

V2 teacher fitting (reproduction; this run already completed with inadequate teacher accuracy):

```bash
python experiments/r65_neural_to_rule/train_teacher.py \
  --config experiments/r65_neural_to_rule/configuration_v2.json \
  --train results/r65_neural_to_rule_h2_20261206_r2/data/train.jsonl \
  --development results/r65_neural_to_rule_h2_20261206_r2/data/development.jsonl \
  --output results/r65_neural_to_rule_h2_20261206_r2/teacher
```

The implementation environment uses Python 3.12, NumPy 2.3.5, scikit-learn 1.8.0, SciPy 1.17.0, and PyTorch 2.6.0+cpu. Install the CPU wheel from the public PyTorch index and the remaining pinned packages from PyPI. `implementation_fixture_v2.json` records the successful v2 fixture environment. The configuration and code are committed before R65 train/development generation. Confirmation data must not be generated unless the frozen development gate passes.

The saved teacher logits can be independently regenerated and replayed with `scripts/archive_r65_teacher_predictions_v2.py` and `scripts/verify_r65_teacher_replay_v2.py`; bootstrap intervals are reproducible with `scripts/bootstrap_r65_teacher_adequacy_v2.py`. Their outputs and the immutable teacher checkpoints are in `results/r65_neural_to_rule_h2_20261206_r2/teacher/`. `implementation_fixture_v2.json` records the v2 fixture under the same result root.

```bash
python scripts/archive_r65_teacher_predictions_v2.py \
  --development results/r65_neural_to_rule_h2_20261206_r2/data/development.jsonl \
  --teacher-dir results/r65_neural_to_rule_h2_20261206_r2/teacher \
  --config experiments/r65_neural_to_rule/configuration_v2.json \
  --output /tmp/r65-teacher-replay

python scripts/verify_r65_teacher_replay_v2.py \
  --development results/r65_neural_to_rule_h2_20261206_r2/data/development.jsonl \
  --teacher-dir results/r65_neural_to_rule_h2_20261206_r2/teacher \
  --archive /tmp/r65-teacher-replay \
  --config experiments/r65_neural_to_rule/configuration_v2.json \
  --report /tmp/r65-teacher-verification.json

python scripts/bootstrap_r65_teacher_adequacy_v2.py \
  --training-report results/r65_neural_to_rule_h2_20261206_r2/teacher/teacher_training.json \
  --output /tmp/r65-teacher-bootstrap.json
```


## V3 query-marked teacher (preregistered)

V3 is a new teacher adequacy study, not a rerun or tuning pass on v2 development. Each query gets an independent copy of its graph with one-hot source and target markers present before both R-GCN layers. Fresh rule/train/development seeds are 6530/6531/6532; confirmation seed 6533 remains sealed. The protocol, config, generator, v3 teacher, and auditor were committed before v3 data generation. The v3 train/dev data now pass the independent audit with zero errors; result data and source hashes are in `results/r65_neural_to_rule_h2_20261206_r3/`. No v3 teacher has been fitted yet. The registered gate remains at least 95% exact development accuracy for each of three teacher seeds. If it fails, no student extraction, speed claim, or confirmation data.

Run the mechanics fixture with `/tmp/r65env/bin/python scripts/verify_r65_fixture_v3.py`. Generate and audit v3 only after its preregistration commit:

```bash
python experiments/r65_neural_to_rule/generate_data_v3.py --stage development --output results/r65_neural_to_rule_h2_20261206_r3/data
python scripts/verify_r65_data_v3.py --data-dir results/r65_neural_to_rule_h2_20261206_r3/data --report results/r65_neural_to_rule_h2_20261206_r3/data_audit.json
```
