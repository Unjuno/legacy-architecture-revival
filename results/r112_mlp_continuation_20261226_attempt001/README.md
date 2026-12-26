# R112 R111 MLP continuation diagnostic — attempt001

**Disposition: `NO_MATERIAL_SIGNAL_FOR_CONTINUATION` on the already-opened R111 development split.** This is post-hoc exploratory evidence, not a confirmation result. It did not reopen the R111 test gate; no test data were accessed.

## Design and execution

R112 loaded each unchanged R111 seed model and called `MLPRegressor.partial_fit` exactly 80 additional times on the same 4,096 training tasks. Outputs were measured after 0, 20, 40, 60 and 80 additional calls on both the R111 training set and its already-viewed 512-task development set. No data, architecture, thresholds, seed, candidate arm or original R111 artifact was changed. The 179 development tasks uniquely identifiable from the 24 membership observations were reported separately.

The diagnostic protocol was committed at `352ecea` before execution. The first independent verifier invocation failed because it asserted that every prediction must be valid; invalid predictions are an expected outcome, not an audit error. That verifier-only defect is preserved in `verification_attempt001.txt`, fixed in `5ac97fb`, then rerun successfully. The model output and metrics did not change. Final audit status: `PASS_R112_OUTPUT_AUDIT`; the verifier loaded no model and independently recomputed grammar validity, observed fit and functional equivalence for each saved train/development prediction.

## Results

|Seed|Dev valid at 0→80|Dev observed fit at 0→80|Dev equivalent at 0→80|Unique tasks fit at 80|
|---:|---:|---:|---:|---:|
|17|302→295 / 512|2→4 / 512|1→0 / 512|0/179|
|23|276→284 / 512|2→1 / 512|0→0 / 512|0/179|
|41|290→280 / 512|2→2 / 512|0→0 / 512|0/179|

Mean development observed-fit rate moved from **0.391% to 0.456%** (+0.065 percentage points). Mean functional-equivalence rate moved from **0.065% to 0%** (−0.065 points). Mean grammar-validity moved from **56.51% to 55.92%** (−0.59 points). No seed fit a unique-candidate development task at any checkpoint. These changes meet the preregistered `NO_MATERIAL_SIGNAL` category; there is no evidence here that this fixed extra budget rescues direct generation.

Training exact-structure recovery declined from 12,233/12,288 (99.55%) at checkpoint 0 to 11,789/12,288 (95.94%) at checkpoint 80. Training observed-fit declined from 12,237/12,288 (99.59%) to 11,837/12,288 (96.33%). The intermediate metrics vary by seed and are all retained in `continuation.json`. The result is not a general conclusion about convergence: it tests one continuation schedule on an already-selected development split. A longer or different optimization schedule, a different loss/representation, or implementation behavior could still matter.

## Cost and limits

The complete continuation plus checkpoint evaluations took 22.383 s wall and 22.365 process CPU-s; peak process RSS was 192,632 KiB. Runtime was Python 3.12.14, NumPy 2.3.5 and scikit-learn 1.8.0 on Intel Xeon Platinum 8573C with one BLAS/OpenMP thread. The script verified the R111 attempt's SHA-256 manifest before loading inputs. No inference latency, energy, new task generation, external model, GPU or test evaluation was involved.

R111's test remains ungenerated. No H08/H10/H06 confirmatory decision changes. The result does not establish an architectural limit or historical failure cause. It modestly weakens “the 80-iteration cap alone explains the dev miss” for this exact continuation schedule, while the structure-output representation and generalization remain unresolved.

## Reproduction

Run from repository root with a fresh, non-existing output directory:

```sh
sha256sum -c results/r111_random_in_family_20261226_attempt001/SHA256SUMS
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  R112_REGISTERED_COMMIT=352ecea \
  python experiments/faustus_minimal/dfa_reconstruction/r112_continue_r111_models.py \
  --attempt results/r111_random_in_family_20261226_attempt001 \
  --out-dir results/r112_mlp_continuation_20261226_attempt001
python scripts/verify_r112_mlp_continuation.py \
  --attempt results/r111_random_in_family_20261226_attempt001 \
  --diagnostic results/r112_mlp_continuation_20261226_attempt001/continuation.json \
  --out results/r112_mlp_continuation_20261226_attempt001/independent_audit.json
```

`SHA256SUMS` binds every result file except itself, including the failed initial verification record.
