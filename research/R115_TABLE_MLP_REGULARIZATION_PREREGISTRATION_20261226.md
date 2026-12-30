# R115: regularization diagnostic for finite DFA table prediction

Status: **PREREGISTERED; NO R115 TASK ROWS GENERATED**.

## Scope and motivation

R113 and the preregistered R114 diagnostic found high training fit but much lower development fit for the direct structure output and a consistent development decline when extending table-MLP iterations from 80 to 320. R115 tests one fixed alternative explanation/intervention: stronger L2 regularization for the 511-output table MLP. The R114 development split is viewed and will not be reused. R115 uses a fresh task seed and disjoint train/development structures.

This finite synthetic study tests one training intervention. It is not a language-model or Structural Hypernetwork evaluation, does not adjudicate H1/H2/H3, and cannot establish historical failure causes. No pretrained model, external API, GPU, or test data are used.

## H/T/D/C/U

- **H:** With architecture, data, initialization, optimizer, and 80-iteration cap fixed, increasing MLP L2 alpha from 1e-4 to 1e-2 raises held-out finite-table bit accuracy by at least one percentage point for every seed, without reducing training accuracy by more than one point.
- **T:** Commit protocol, runner, and independent verifier before creating task rows. Generate 4,096 train and 512 development DFAs from the frozen 56,014-member grammar, using data seed 1152026 and the first deterministic split offset where all six nonempty self-loop-count families occur in both partitions. Each task has 24 deterministic membership observations. Fit T-alpha1e-4 and T-alpha1e-2 for seeds 17, 23, 41 using hidden widths 128/64, ReLU, Adam, batch 128, learning rate 1e-3, max_iter 80, early_stopping=False, tol=1e-5, n_iter_no_change=15. Save train/dev predictions and model files. No test split is built.
- **D:** Per seed, task-paired bootstrap 95% intervals for high-alpha minus low-alpha mean per-task 511-bit accuracy; 10,000 draws, PCG64 seed 115202612. `SUPPORTS_REGULARIZATION` requires dev point improvement ≥0.01, dev CI lower bound >0, and train point change ≥−0.01 for each seed. `NO_MATERIAL_DEV_GAIN` requires dev CI upper bound ≤0 for each seed. Otherwise `UNCERTAIN`. No pooled-seed inference.
- **C:** Alpha may change optimization dynamics rather than overfit alone; multi-output capacity, target complexity, sample composition and seed can dominate. Stronger regularization may improve the dev mean while degrading some word/task subgroups. No tuning or selection is allowed after seeing R115 development results.
- **U:** DFA structures are the sampling units, and the same task rows are paired within each seed. Report per-seed bootstrap intervals. Seeds share task cases. Record exact code/data/model hashes, fit/inference cost, environment, warnings, memory and all predictions. These results apply only to this synthetic grammar/split.

## Integrity and reproducibility

Use R110 grammar source SHA-256 `418299c52883db0b05bace3dd3dc71e74ff0fa50ad0c9f78881f61932b60df3c`. The independent verifier rebuilds grammar and data split, checks every target/observation and prediction array, model hashes, recomputes per-task scores and bootstrap intervals without importing the R115 runner or loading models. Thread limits are one for BLAS/OpenMP. CPU cap 1,800 seconds and peak RSS cap 1 GiB; preserve partial output on a cap abort. No confirmation data are generated.

## Reproduction

```sh
python experiments/faustus_minimal/dfa_reconstruction/r115_table_mlp_regularization.py build-dev --out results/r115_table_mlp_regularization_20261226_attempt001/train_dev.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 R115_REGISTERED_COMMIT=<commit> python experiments/faustus_minimal/dfa_reconstruction/r115_table_mlp_regularization.py run-dev --data results/r115_table_mlp_regularization_20261226_attempt001/train_dev.json --out-dir results/r115_table_mlp_regularization_20261226_attempt001/run001
python scripts/verify_r115_table_mlp_regularization.py --data results/r115_table_mlp_regularization_20261226_attempt001/train_dev.json --results results/r115_table_mlp_regularization_20261226_attempt001/run001/dev_results.json --predictions results/r115_table_mlp_regularization_20261226_attempt001/run001/predictions.npz --out results/r115_table_mlp_regularization_20261226_attempt001/run001/independent_audit.json
```
