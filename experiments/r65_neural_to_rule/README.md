# R65 neural-to-rule H2 study

The registered question is whether a trained relation-aware GNN's behavior on minimal two-edge probes can be compiled into a 16-row relation-composition table and used by a typed marker-passing runtime. The exact preregistered H2 plan is `research/R65_NEURAL_TO_RULE_KNOWLEDGE_TRANSFER_PLAN.md`; the model/data configuration is `configuration_v1.json`.

**Status: NOT_RUN.** No R65 dataset has been generated and no teacher has been fit or evaluated. Only the implementation fixture has run. It checks a hand-enumerated two-edge closure, teacher-output-to-table selection, CPU R-GCN forward/backward tensor shapes, and finite gradients. The fixture does not establish teacher adequacy, knowledge transfer, accuracy, or efficiency.

Run the fixture with:

```bash
python scripts/verify_r65_fixture.py
```

The implementation environment uses Python 3.12, NumPy 2.3.5, scikit-learn 1.8.0, SciPy 1.17.0, and PyTorch 2.6.0+cpu. Install the CPU wheel from the public PyTorch index and the remaining pinned packages from PyPI. `implementation_fixture_v1.json` records the successful fixture environment. The configuration and code are committed before R65 train/development generation. Confirmation data must not be generated unless the frozen development gate passes.
