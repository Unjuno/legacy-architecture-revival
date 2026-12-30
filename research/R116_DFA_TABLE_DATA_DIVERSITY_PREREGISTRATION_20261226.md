# R116: data diversity under matched table-MLP update budget

Status: **PREREGISTERED; NO R116 TASK ROWS GENERATED**.

## Scope

R113–R115 show that the table predictor's training fit and development score respond differently to iteration budget and L2 alpha. R116 tests whether more distinct synthetic task tables help under a matched optimizer-update and example-presentation budget. It uses a fresh seed, a fixed architecture and alpha 1e-4. The training subsets are nested prefixes of one deterministic random ordering.

This tests synthetic sample supply, not historical causation, real data, a generative model, Structural Hypernetworks, or H1/H2/H3. No pretrained model, API, GPU, or confirmation split is used.

## H/T/D/C/U

- **H:** With table size, MLP, alpha, batch size and random initialization fixed, 8,192 distinct train tasks (80 epochs) yield at least +1 percentage point development table accuracy over 2,048 train tasks (320 epochs) for each seed, when both conditions process exactly 655,360 task examples and execute exactly 5,120 minibatch updates. The 4,096-task/160-epoch condition is an intermediate point and should not be worse than the 2,048 condition on development.
- **T:** Commit protocol, runner and independent verifier before task data. Generate 8,192 train plus 512 development DFAs from the frozen 56,014-member grammar with seed 1162026. Choose first deterministic split where all six self-loop families occur in every training prefix of size 2,048, 4,096 and 8,192 and in development. Each task has 24 deterministic membership observations. For seeds 17, 23, 41, fit one 511-output MLP for each prefix: N=2,048/max_iter=320; N=4,096/max_iter=160; N=8,192/max_iter=80. All use widths 128/64, ReLU, Adam, alpha=1e-4, batch=128, learning rate 1e-3, early_stopping=False, tol=0, and patience=max_iter+1 so all requested epochs run. Each condition therefore has the same number of batch updates and target presentations. No test rows are generated.
- **D:** Paired task-bootstrap 95% intervals for dev per-task 511-bit accuracy differences, 10,000 draws, PCG64 seed 116202612, separately per seed. `SUPPORTS_DATA_DIVERSITY` requires 8,192−2,048 ≥+0.01 and lower CI >0 for all seeds, 8,192−4,096 ≥0 for all seeds, all fits to reach the requested epoch count, and measured process CPU for the 8,192 arm within 20% of the 2,048 arm per seed. `NO_MATERIAL_DATA_DIVERSITY_GAIN` requires all 8,192−2,048 dev interval upper bounds ≤0. Otherwise `UNCERTAIN`. Training fit and all three pairwise contrasts are reported. No pooled-seed inference.
- **C:** Equal examples-presented and update counts do not guarantee equal floating-point operation counts or optimization progress; batch order and number of passes differ by condition. The larger set may contain more varied structures but also have fewer passes per task. CPU may differ because cache and data movement differ. This design does not establish that data scarcity was the historical cause of any model's failure.
- **U:** Task structures are independent sampling units; models within a seed share a task sample and the nested conditions overlap. Bootstrap intervals are paired per dev task within seed. Seeds share all dev tasks and are not pooled. Save raw task-level predictions, model hashes, n_iter, CPU/wall time, peak RSS, convergence state, environment, storage and output errors. If any fit stops early or update counts differ, mark the matched-budget contrast invalid and disposition `UNCERTAIN`.

## Integrity

Use R110 grammar source SHA-256 `418299c52883db0b05bace3dd3dc71e74ff0fa50ad0c9f78881f61932b60df3c`. Independent verifier rebuilds grammar and split, checks all task targets and observations, verifies equal sample/update counts and prediction/model hashes, and recomputes all metrics/intervals without importing the runner or loading models. CPU only, one BLAS/OpenMP thread; cap 1,800 CPU-s and 1 GiB peak RSS. Preserve partial outputs on cap abort.

## Reproduction

```sh
python experiments/faustus_minimal/dfa_reconstruction/r116_table_data_diversity.py build-dev --out results/r116_table_data_diversity_20261226_attempt001/train_dev.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 R116_REGISTERED_COMMIT=<commit> python experiments/faustus_minimal/dfa_reconstruction/r116_table_data_diversity.py run-dev --data results/r116_table_data_diversity_20261226_attempt001/train_dev.json --out-dir results/r116_table_data_diversity_20261226_attempt001/run001
python scripts/verify_r116_table_data_diversity.py --data results/r116_table_data_diversity_20261226_attempt001/train_dev.json --results results/r116_table_data_diversity_20261226_attempt001/run001/dev_results.json --predictions results/r116_table_data_diversity_20261226_attempt001/run001/predictions.npz --out results/r116_table_data_diversity_20261226_attempt001/run001/independent_audit.json
```
