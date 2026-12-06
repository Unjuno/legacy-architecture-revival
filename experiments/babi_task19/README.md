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

The relational GCN adequacy screen is complete: two relation-aware message-passing layers over parsed graphs, width 128, three fixed seeds, no attention or entity-name embeddings. The r3 run passes at 100% for all three seeds; see `results/babi_task19_rgcn_adequacy_20261204_r3/README.md`.

Run from the clean registered commit into a fresh output directory:

```sh
.venv-r7/bin/python experiments/babi_task19/rgcn_adequacy.py --run <fresh-empty-result-dir> <REGISTERED_COMMIT>
.venv-r7/bin/python scripts/verify_babi_rgcn_adequacy.py --archive data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz --run <run-dir>
```

## Preregistered complete-path H3 confirmation

The separate [H3 protocol](../../research/R3_BABI_TASK19_H3_RGCN_CONFIRMATION_PLAN.md), coordinator/isolated workers (`h3_confirm.py`), and independent verifier (`scripts/verify_babi_task19_h3.py`) froze marker propagation as primary, BFS as the algorithmic reference, and the R-GCN seed-11 checkpoint as the learned baseline. The selected checkpoint and train-derived label map are hash-pinned. The one-time confirmation run is complete and independently audited; the test member is closed to further selection. It used batch size one and seven passes per isolated method, including amortized parser/graph build, per-query R-GCN tensorization, execution, and output serialization.

The result is `H3_PASS_NARROW_SYNTHETIC_TASK`: all three methods reached 100% on 1,000 questions; marker was 20.20× faster than R-GCN end-to-end (story-cluster 95% CI 19.67–20.67×) and used lower peak RSS (36,916 vs 238,456 KiB). This is a Python scalar versus PyTorch CPU implementation comparison on pre-parsed bAbI graphs; it does not test H1, H2, language extraction, or historical causation. See `results/babi_task19_h3_rgcn_20261204_r1/README.md`.

Run once from the clean registered commit into a fresh output directory:

```sh
.venv-r7/bin/python experiments/babi_task19/h3_confirm.py --run <fresh-empty-result-dir> --registered-commit 7692b5615631c8256cbe2028eb4da1ae487e31b7
.venv-r7/bin/python scripts/verify_babi_task19_h3.py --archive data/third_party/babi_v1.2/tasks_1-20_v1-2.tar.gz --run <run-dir>
```

The registered test run already exists at `results/babi_task19_h3_rgcn_20261204_r1/`; do not rerun it for model selection or tune on its test member. The archive's independent audit passes.

## R10 fresh generated H1/H2 feasibility

The new [R10 protocol](../../research/R10_TASK19_GENERATED_H1_H2_PLAN.md) uses only project-generated worlds; it never reads the bAbI archive. The mechanics-only train/validation sample is in `results/r10_generated_mechanics_20261204_r1/`. The frozen candidate-feasibility runner and independent audit are `r10_feasibility.py` and `scripts/verify_r10_feasibility.py`. Their committed invocation is train/validation only and has no test split path:

```bash
.venv-r7/bin/python experiments/babi_task19/r10_feasibility.py --run results/r10_feasibility_YYYYMMDD_r1 --registered-commit <COMMIT>
.venv-r7/bin/python scripts/verify_r10_feasibility.py --run results/r10_feasibility_YYYYMMDD_r1
```

The synthetic test set remains ungenerated pending validation candidate adequacy. Do not use prior Task19 or Task17 test data.
