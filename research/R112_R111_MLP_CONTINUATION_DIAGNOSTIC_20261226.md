# R112: post-hoc continuation diagnostic for R111 DFA MLPs

Status: **PREREGISTERED EXPLORATORY DIAGNOSTIC; R111 DEVELOPMENT DATA ALREADY OPENED**. This is not a confirmatory study and cannot reopen the R111 test gate. No R110 or R111 test data may be generated or scored.

## Purpose

R111's direct MLPs fit nearly all training structures but fail to fit the 24 observed labels on any of 179 uniquely identifiable development tasks. All three fits reached 80 iterations and emitted convergence warnings. This diagnostic asks whether continuing the already-fitted optimizer for a fixed additional budget changes direct-output validity, observation fit, or functional equivalence on those same already-viewed development tasks. It does not claim that additional iterations solve the generalization problem.

## H/T/D/C/U

- **H:** Additional optimization of the same weights on the same R111 training examples can improve held-out development membership fit and/or functional equivalence; improvement is a possible contributor to R111 failure, not proof of its historical or sole cause.
- **T:** Load the exact three R111 seed models from attempt001, preserve each original file, and run exactly 80 additional calls to scikit-learn `MLPRegressor.partial_fit` on the unchanged 4,096 training rows and targets. Record direct outputs on train and the already-opened 512 development rows at continuation checkpoints 0, 20, 40, 60 and 80. Do not tune, early-stop, modify the architecture, regenerate data, or inspect test data. Commit code/protocol before creating the diagnostic output.
- **D:** Descriptive categories only. `FAVORABLE_OPTIMIZATION_SIGNAL` if mean per-seed development observed-fit gain from epoch 0 to 80 is at least 10 percentage points, mean functional-equivalence gain at least 5 points, and no seed loses more than 2 points on either measure. `NO_MATERIAL_SIGNAL` if both mean gains are under 2 points and no seed gains 5 points on either measure. Otherwise `MIXED`. These thresholds describe this opened split only and are not a pass/fail hypothesis test.
- **C:** Continued Adam steps may not preserve identical optimizer state; a gain can reflect more updates, not a uniquely identified convergence cause. The same development cases selected R111's gate, so gains are post-selection and not independent evidence. A failure to improve could reflect representation, objective, labels, implementation, or optimization schedule.
- **U:** Three fixed seed models and one already-viewed 512-task development split; tasks are the unit for descriptive rates, not independent confirmation. No confidence interval or population-level claim. Record raw outputs, fit steps, wall/CPU time, peak RSS, package versions, model/data/code hashes. Energy and clock frequency are unavailable.

## Fixed inputs and procedure

Use only `results/r111_random_in_family_20261226_attempt001/train_dev.json`, `dev_results.json`, and the three saved `models/seed_*.joblib` files. Validate the R111 attempt checksum manifest before execution. The base scorer, model files, data, A/B/C predictions, R111 gate and original metrics remain unchanged. The continuation runner writes to a new directory and refuses overwrites.

At each checkpoint compute (a) grammar-valid direct output rate, (b) fit to each task's 24 membership observations, (c) functional equivalence to the known synthetic target, and (d) train-side versions of the same metrics. Report the 179 uniquely identifiable development subset separately. Compare to epoch-0 outputs saved in R111. A classical candidate-elimination arm is a frozen descriptive reference only; no retraining or C reranking is performed in this diagnostic.

## Commands

```sh
sha256sum -c results/r111_random_in_family_20261226_attempt001/SHA256SUMS
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  R112_REGISTERED_COMMIT="$(git rev-parse --short HEAD)" \
  python experiments/faustus_minimal/dfa_reconstruction/r112_continue_r111_models.py \
  --attempt results/r111_random_in_family_20261226_attempt001 \
  --out-dir results/r112_mlp_continuation_20261226_attempt001
python scripts/verify_r112_mlp_continuation.py \
  --attempt results/r111_random_in_family_20261226_attempt001 \
  --diagnostic results/r112_mlp_continuation_20261226_attempt001/continuation.json \
  --out results/r112_mlp_continuation_20261226_attempt001/independent_audit.json
```

The continuation runner and independent verifier are frozen in the same commit as this protocol. No existing R111 artifact is overwritten. Overall project status stays ACTIVE / NOT COMPLETE regardless of this diagnostic.
