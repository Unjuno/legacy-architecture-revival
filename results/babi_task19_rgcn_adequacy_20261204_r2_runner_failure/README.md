# bAbI Task 19 R-GCN adequacy — holdout record-shape failure

Status: **NOT_RUN / RUNNER_ERROR**. This is the second invocation after the first class-index bug was corrected. The runner passed commit and source archive checks, opened only train and validation, and completed one training epoch. It then failed before writing metrics or checkpoints because internal holdout rows are prepared tuples but the accuracy code accessed them as dictionaries (`TypeError: tuple indices must be integers or slices, not str`). No external validation score was produced. The official test member was not opened, hashed, extracted or scored.

- Attempted clean commit: `be7ee1c85576290b3030bb72e9f632b0a74fd965`.
- Command: `.venv-r7/bin/python experiments/babi_task19/rgcn_adequacy.py --run results/babi_task19_rgcn_adequacy_20261204_r1 be7ee1c85576290b3030bb72e9f632b0a74fd965`.
- Correction: internal-holdout accuracy now compares against the train-derived answer label saved in tuple field 3.
- No task, model, seed, training schedule, metric, or decision threshold changed. See [the registered protocol amendment](../../../research/R3_BABI_TASK19_RGCN_ADEQUACY_PLAN.md).
