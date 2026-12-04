# bAbI Task 19 R-GCN adequacy — class-index inversion failure

Status: **NOT_RUN / RUNNER_ERROR**. This is the first invocation after R-GCN preregistration. It passed the clean-commit and dataset archive digest guards, opened only the train and validation members, parsed them and executed one training epoch. The internal holdout prediction failed with `KeyError: 6` because the runner indexed a class-to-ID dictionary in reverse. It produced no validation metrics, checkpoints, or prediction rows. The official test member was not opened, hashed, extracted or scored.

- Registered code commit: `2c6059da550c1746ecd7c7fd6ceee770b96ab2b4`.
- Command: `.venv-r7/bin/python experiments/babi_task19/rgcn_adequacy.py --run results/babi_task19_rgcn_adequacy_20261204_r1 2c6059da550c1746ecd7c7fd6ceee770b96ab2b4`.
- Correction: explicitly invert the train-derived label-to-ID map before translating predicted class IDs. The protocol and thresholds are unchanged.
- The corrected run uses a different output directory and a new clean registered commit. See the amendment in [the protocol](../../../research/R3_BABI_TASK19_RGCN_ADEQUACY_PLAN.md).
