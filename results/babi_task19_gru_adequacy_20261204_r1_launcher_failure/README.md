# bAbI Task 19 GRU adequacy — launcher failure

Status: **NOT_RUN / IMPORT_ERROR**. This archive preserves the first attempted command after the screen preregistration. Python failed while importing `experiments.babi_task19.feasibility` because the runner had not added the repository root to `sys.path`.

- Command: `.venv-r7/bin/python experiments/babi_task19/gru_adequacy.py --run results/babi_task19_gru_adequacy_20261204_r1 a3628531e98e7a7ff768bb90f3a18e1f5a67b38a`
- Failure: `ModuleNotFoundError: No module named 'experiments'` at runner import, before `run()`.
- Data access: none. The dataset archive and all members were not opened or hashed; no output directory was created; no model was fitted; test remained unopened.
- Correction: add repository root derived from the script path to `sys.path` in runner and verifier. No protocol or threshold changed. See the amendment in [the preregistration](../../../research/R3_BABI_TASK19_GRU_ADEQUACY_PLAN.md).
- Retry will use a fresh clean commit and a new output directory.
