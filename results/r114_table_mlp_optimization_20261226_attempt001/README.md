# R114 table-MLP optimization diagnostic — attempt001

**Disposition: `UNCERTAIN`; independent audit `PASS_R114_DATA_AND_OUTPUT_AUDIT`.** The iteration-cap change raises training table accuracy by about 2.3 percentage points for every seed, but lowers development accuracy by 3.48–3.81 points. No test rows were generated; this diagnostic has no confirmation split.

## Preregistered comparison

Protocol and code were committed before generating R114 task rows (`8dae9e5`; R114 protocol SHA-256 `e8889939791de688668d56c3e5af0144ef74682ee7e18925b44c77fd20d5bead`). The fresh sample contains 4,096 train and 512 development four-state binary DFAs (sample offset 2) from the frozen 56,014-structure R110 grammar. All six self-loop families occur in both splits. Each task has 24 membership observations. No test rows exist.

B80 predicts 36 DFA slots. T80 and T320 predict the same 511 finite membership labels. Architecture, input, data, seed, optimizer and all settings are fixed; only T's maximum iterations change from 80 to 320. This is an optimization diagnostic. It is not a generative-language-model comparison and does not adjudicate H1/H2/H3.

## Results

|Seed|B80 train / dev bit accuracy|T80 train / dev|T320 train / dev|T320−T80 train, paired 95% CI|T320−T80 dev, paired 95% CI|
|---:|---:|---:|---:|---:|---:|
|17|99.92% / 54.04%|88.57% / 70.49%|90.90% / 66.68%|+2.328 pp [2.256, 2.401]|−3.813 pp [−4.316, −3.311]|
|23|99.92% / 53.68%|88.56% / 70.92%|90.84% / 67.29%|+2.275 pp [2.205, 2.346]|−3.637 pp [−4.148, −3.145]|
|41|99.88% / 54.28%|88.67% / 71.02%|91.05% / 67.54%|+2.377 pp [2.308, 2.446]|−3.479 pp [−4.011, −2.963]|

The training gain is below the preregistered +5 pp support threshold. Development changes are negative for all seeds, so the support rule fails. The training intervals do not satisfy the preregistered no-material-gain rule either; disposition is therefore **UNCERTAIN**. This is evidence that the particular longer optimization schedule trades better training fit for worse dev fit on this sample. It does not establish whether the cause is overfitting, multi-output optimization, inductive bias, or task variation.

B80 has 99.88–99.92% train membership accuracy and 53.68–54.28% dev accuracy; grammar-valid dev outputs are 286–294 / 512 and exact function equivalence is 0 / 512. T80 and T320 have zero exact-table dev outputs. These are bounded synthetic results, not evidence of historical failure causes.

## Cost and environment

The fit and score process used 185.66 CPU-s / 185.89 s wall and peak RSS 296,464 KiB. Runtime: Python 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0, Intel Xeon Platinum 8573C, one BLAS/OpenMP thread. Per seed, B80 fit took 6.98–8.67 s, T80 8.89–10.16 s and T320 36.34–42.16 s. Median batch-one inference samples including row encoding and output decoding/thresholding: B80 67.84–69.68 μs, T80 56.53–58.48 μs, T320 58.06–59.34 μs. These timing figures are descriptive on this host and do not claim a quality-qualified speed advantage. Model files are about 2.27 MB (B80), 2.77 MB (T80), and 2.77 MB (T320). Energy was not measured.

## Audit and artifacts

The independent verifier rebuilds the grammar, reproduces the deterministic split and labels, checks every model hash and saved prediction shape, recomputes B/T metrics and paired intervals without importing the R114 runner or loading models, and confirms no test rows. Audit status: `PASS_R114_DATA_AND_OUTPUT_AUDIT`.

- `train_dev.json`: generated task inputs/targets and split metadata.
- `run001/dev_results.json`: metrics, intervals, convergence, fit cost, timings, environment and model hashes.
- `run001/predictions.npz`: train/development raw float32 predictions.
- `run001/models/`: nine saved model files.
- `run001/independent_audit.json`: independent verification.
- `SHA256SUMS`: artifact manifest.

## Reproduction

From repository root in the recorded Python environment:

```sh
python experiments/faustus_minimal/dfa_reconstruction/r114_table_mlp_optimization_diagnostic.py build-dev --out results/r114_table_mlp_optimization_20261226_attempt001/train_dev.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 R114_REGISTERED_COMMIT=8dae9e5 python experiments/faustus_minimal/dfa_reconstruction/r114_table_mlp_optimization_diagnostic.py run-dev --data results/r114_table_mlp_optimization_20261226_attempt001/train_dev.json --out-dir results/r114_table_mlp_optimization_20261226_attempt001/run001
python scripts/verify_r114_table_mlp_optimization.py --data results/r114_table_mlp_optimization_20261226_attempt001/train_dev.json --results results/r114_table_mlp_optimization_20261226_attempt001/run001/dev_results.json --predictions results/r114_table_mlp_optimization_20261226_attempt001/run001/predictions.npz --out results/r114_table_mlp_optimization_20261226_attempt001/run001/independent_audit.json
sha256sum -c results/r114_table_mlp_optimization_20261226_attempt001/SHA256SUMS
```

The registered output paths now exist; a full replay requires a new attempt directory and a correspondingly recorded command. Do not reuse or replace this attempt's outputs.

## Next step

Do not increase the iteration cap again on this development split. A fresh preregistered study should distinguish output-head capacity/regularization and target encoding from iteration budget, with offline information and compute logged for both classical and learned routes. The overall research objective remains active.
