# R115 table-MLP regularization diagnostic — attempt001

**Disposition: `UNCERTAIN`; independent audit `PASS_R115_DATA_AND_OUTPUT_AUDIT`.** On a fresh synthetic split, α=1e−2 raised held-out bit accuracy by 2.04–2.39 percentage points for every seed. It also lowered training accuracy by 2.51–2.58 points, exceeding the preregistered maximum 1 pp training penalty. The support criterion therefore fails; the no-material-dev-gain criterion fails too. No test rows were generated.

## Preregistered design

The protocol and source were committed before data generation (`c32385e`). R115 uses 4,096 training and 512 development four-state DFAs from the frozen 56,014-member grammar (sample offset 0), with 24 observed memberships per task. All six self-loop-count families occur in both partitions. The only model difference is L2 alpha, 1e−4 versus 1e−2. Both variants use the same 128/64 MLP, ReLU, Adam, batch 128, learning rate 1e−3, 80 iteration cap, and seeds 17/23/41. No confirmation split or R114 task data were used.

## Results

|Seed|α=1e−4 train/dev|α=1e−2 train/dev|Training change (95% CI)|Development change (95% CI)|
|---:|---:|---:|---:|---:|
|17|88.73% / 70.74%|86.15% / 73.13%|−2.580 pp [−2.657, −2.504]|+2.391 pp [+1.922, +2.883]|
|23|88.68% / 70.89%|86.15% / 73.18%|−2.529 pp [−2.606, −2.455]|+2.293 pp [+1.765, +2.841]|
|41|88.83% / 70.99%|86.32% / 73.03%|−2.512 pp [−2.586, −2.438]|+2.035 pp [+1.565, +2.518]|

Means: low-alpha train 88.75%, dev 70.87%; high-alpha train 86.21%, dev 73.11%. All intervals are paired task bootstrap intervals per seed (10,000 draws, PCG64 seed 115202612). Neither alpha yields exact 511-bit table recovery on the dev tasks. The stronger alpha stops after 39–40 iterations while low alpha reaches the cap 80.

The result is consistent with a train/development tradeoff under this one regularization change. It does not prove a general regularization benefit or identify why the tradeoff occurs. Under the frozen rule, development improvement is not enough because the training loss exceeds the allowed one-point margin. No condition was selected or tuned after seeing this split.

## Cost and environment

Total fitting/scoring process: 45.12 CPU-s, 45.18 s wall, peak RSS 291,416 KiB. Per seed fit times: α=1e−4 8.27–8.50 s; α=1e−2 4.07–4.52 s. Model inference medians are recorded with raw timings in `dev_results.json`; they are roughly 57–63 μs on this host and do not imply an H3 advantage. Python 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0, Intel Xeon Platinum 8573C, one BLAS/OpenMP thread. Energy was not measured.

## Audit and reproduction

Independent audit rebuilds the grammar/split and every task label, checks model hashes and prediction shapes, recomputes paired metrics/intervals without importing the R115 runner or loading models, and confirms no test rows.

```sh
python experiments/faustus_minimal/dfa_reconstruction/r115_table_mlp_regularization.py build-dev --out results/r115_table_mlp_regularization_20261226_attempt001/train_dev.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 R115_REGISTERED_COMMIT=c32385e python experiments/faustus_minimal/dfa_reconstruction/r115_table_mlp_regularization.py run-dev --data results/r115_table_mlp_regularization_20261226_attempt001/train_dev.json --out-dir results/r115_table_mlp_regularization_20261226_attempt001/run001
python scripts/verify_r115_table_mlp_regularization.py --data results/r115_table_mlp_regularization_20261226_attempt001/train_dev.json --results results/r115_table_mlp_regularization_20261226_attempt001/run001/dev_results.json --predictions results/r115_table_mlp_regularization_20261226_attempt001/run001/predictions.npz --out results/r115_table_mlp_regularization_20261226_attempt001/run001/independent_audit.json
sha256sum -c results/r115_table_mlp_regularization_20261226_attempt001/SHA256SUMS
```

The archived data, raw predictions, models, metrics, audit and checksums are retained. Output paths now exist; use a fresh attempt directory for any exact replay. R115 is a diagnostic, not H1/H2/H3 confirmation or a generative-model evaluation. Overall program remains active.
