# bAbI Task 19 feasibility audit

This script parses only the pinned `en-valid-10k` training and validation members from the CC BY 3.0 source archive. It has no test-member path and does not fit a model. The frozen protocol is [`research/R3_BABI_TASK19_FEASIBILITY_PLAN.md`](../../research/R3_BABI_TASK19_FEASIBILITY_PLAN.md).

After the plan, implementation amendment and runner are committed, run from repository root:

```bash
python experiments/babi_task19/feasibility.py \
  --run results/babi_task19_feasibility_YYYYMMDD REGISTERED_COMMIT_SHA
```

The runner checks the source archive SHA-256 and clean registered Git commit, reads only `qa19_train.txt` and `qa19_valid.txt`, and writes validation predictions, story-cluster bootstrap intervals, parser coverage, latency components, environment and checksums. It refuses to overwrite a nonempty result directory. The test split is not opened, hashed, extracted or evaluated.

## Attention-free GRU adequacy screen

The next registered comparator screen is `gru_adequacy.py`, using a single-layer GRU encoder/decoder on the same parsed facts and query endpoints as BFS/marker propagation. It has no attention and reads only the licensed train/validation members. See `research/R3_BABI_TASK19_GRU_ADEQUACY_PLAN.md`. It is a validation comparator gate only; it cannot itself establish H3. Do not open Task 19 test data without a separate frozen H3 plan.

Environment: Python 3.12.14, PyTorch 2.6.0+cpu, NumPy 2.5.5, one torch thread. The shared venv used for execution is not part of the repository; install from `gru_requirements.txt` in a clean CPU environment.

After preregistration, reproduce with:

```sh
.venv-r7/bin/python experiments/babi_task19/gru_adequacy.py --run results/babi_task19_gru_adequacy_20261204_r1 <REGISTERED_COMMIT>
.venv-r7/bin/python scripts/verify_babi_gru_adequacy.py --archive data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz --source data/third_party/babi_v1.2 --run results/babi_task19_gru_adequacy_20261204_r1
```
