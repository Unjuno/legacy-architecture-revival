# R65 neural-to-rule H2 study

The registered question is whether a trained relation-aware GNN's behavior on minimal two-edge probes can be compiled into a 16-row relation-composition table and used by a typed marker-passing runtime. The exact preregistered H2 plan is `research/R65_NEURAL_TO_RULE_KNOWLEDGE_TRANSFER_PLAN.md`; the model/data configuration is `configuration_v1.json`.

**Status: v1 FAIL_DATA_AUDIT; v2 DATA_AUDIT_PASS; H2 NOT_RUN.** The v1 audit failure is preserved under `results/r65_neural_to_rule_h2_20261205_r1/attempt_001/`. V2 uses even entity counts and fresh seeds; its independent audit reports zero errors. The implementation fixture checks a hand-enumerated two-edge closure, teacher-output-to-table selection, CPU R-GCN forward/backward tensor shapes, and finite gradients. No teacher adequacy, knowledge transfer, accuracy, or efficiency result exists yet.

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

The generator intentionally refuses the `confirmation` stage. Do not fit a teacher until the data audit passes and all input hashes are committed.

V2 teacher fitting, only after a PASS audit:

```bash
python experiments/r65_neural_to_rule/train_teacher.py \
  --config experiments/r65_neural_to_rule/configuration_v2.json \
  --train results/r65_neural_to_rule_h2_20261206_r2/data/train.jsonl \
  --development results/r65_neural_to_rule_h2_20261206_r2/data/development.jsonl \
  --output results/r65_neural_to_rule_h2_20261206_r2/teacher
```

The implementation environment uses Python 3.12, NumPy 2.3.5, scikit-learn 1.8.0, SciPy 1.17.0, and PyTorch 2.6.0+cpu. Install the CPU wheel from the public PyTorch index and the remaining pinned packages from PyPI. `implementation_fixture_v1.json` records the successful fixture environment. The configuration and code are committed before R65 train/development generation. Confirmation data must not be generated unless the frozen development gate passes.
