# bAbI Task 19 feasibility audit

This script parses only the pinned `en-valid-10k` training and validation members from the CC BY 3.0 source archive. It has no test-member path and does not fit a model. The frozen protocol is [`research/R3_BABI_TASK19_FEASIBILITY_PLAN.md`](../../research/R3_BABI_TASK19_FEASIBILITY_PLAN.md).

After the plan, implementation amendment and runner are committed, run from repository root:

```bash
python experiments/babi_task19/feasibility.py \
  --run results/babi_task19_feasibility_YYYYMMDD REGISTERED_COMMIT_SHA
```

The runner checks the source archive SHA-256 and clean registered Git commit, reads only `qa19_train.txt` and `qa19_valid.txt`, and writes validation predictions, story-cluster bootstrap intervals, parser coverage, latency components, environment and checksums. It refuses to overwrite a nonempty result directory. The test split is not opened, hashed, extracted or evaluated.

## Attention-free GRU adequacy screen

The preregistered `gru_adequacy.py` screen uses a single-layer GRU encoder/decoder on the same parsed facts and query endpoints as BFS/marker propagation. It has no attention and reads only the licensed train/validation members. The run fails its 95% comparator gate (best width-256 mean exact accuracy 21.0%); independent audit passes. See `research/R3_BABI_TASK19_GRU_ADEQUACY_PLAN.md` and `results/babi_task19_gru_adequacy_20261204_r1/README.md`. H3 remains NOT_RUN and Task 19 test remains closed for this candidate.

Environment: Python 3.12.14, PyTorch 2.6.0+cpu, NumPy 2.5.5, one torch thread. The shared venv used for execution is not part of the repository; install from `gru_requirements.txt` in a clean CPU environment.

Reproduce from the frozen clean code commit into a new empty result directory:

```sh
.venv-r7/bin/python experiments/babi_task19/gru_adequacy.py --run <fresh-empty-result-dir> 4a46a4a67961df23f1a52c3f7a9c3cc1b1fde28c
.venv-r7/bin/python scripts/verify_babi_gru_adequacy.py --archive data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz --source data/third_party/babi_v1.2 --run <run-dir>
```

## Relational GCN adequacy screen

The next distinct comparator is registered in `research/R3_BABI_TASK19_RGCN_ADEQUACY_PLAN.md`; runner and independent verifier are `rgcn_adequacy.py` and `scripts/verify_babi_rgcn_adequacy.py`. It uses two relation-aware message-passing layers over parsed graphs, width 128, three fixed seeds, and no attention or entity-name embeddings. The only permitted data are train and validation. The corrected r3 run passes adequacy at 100% for all three seeds; see `results/babi_task19_rgcn_adequacy_20261204_r3/README.md`. Its separate complete-path H3 test is not yet run and the test member remains unopened.

Run from the clean registered commit into a fresh output directory:

```sh
.venv-r7/bin/python experiments/babi_task19/rgcn_adequacy.py --run <fresh-empty-result-dir> <REGISTERED_COMMIT>
.venv-r7/bin/python scripts/verify_babi_rgcn_adequacy.py --archive data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz --run <run-dir>
```

## Preregistered complete-path H3 confirmation

The separate [H3 protocol](../../research/R3_BABI_TASK19_H3_RGCN_CONFIRMATION_PLAN.md), coordinator/isolated workers (`h3_confirm.py`), and independent verifier (`scripts/verify_babi_task19_h3.py`) freeze marker propagation as primary, BFS as the algorithmic reference, and the R-GCN seed-11 checkpoint as the learned baseline. The selected checkpoint and train-derived label map are hash-pinned. Test remains closed until protocol and code are committed. The run uses batch size one and seven passes per isolated method. It includes amortized parser/graph build, per-query R-GCN tensorization, execution, and output serialization; each component is saved and checked against total path time.

Run once from the clean registered commit into a fresh output directory:

```sh
.venv-r7/bin/python experiments/babi_task19/h3_confirm.py --run <fresh-empty-result-dir> --registered-commit <REGISTERED_COMMIT>
.venv-r7/bin/python scripts/verify_babi_task19_h3.py --archive data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz --run <run-dir>
```

## R10 fresh generated H1/H2 feasibility

The new [R10 protocol](../../research/R10_TASK19_GENERATED_H1_H2_PLAN.md) uses only project-generated worlds; it never reads the bAbI archive. The mechanics-only train/validation sample is in `results/r10_generated_mechanics_20261204_r1/`. The frozen candidate-feasibility runner and independent audit are `r10_feasibility.py` and `scripts/verify_r10_feasibility.py`. Their committed invocation is train/validation only and has no test split path:

```bash
.venv-r7/bin/python experiments/babi_task19/r10_feasibility.py --run results/r10_feasibility_YYYYMMDD_r1 --registered-commit <COMMIT>
.venv-r7/bin/python scripts/verify_r10_feasibility.py --run results/r10_feasibility_YYYYMMDD_r1
```

The synthetic test set remains ungenerated pending validation candidate adequacy. Do not use prior Task19 or Task17 test data.
