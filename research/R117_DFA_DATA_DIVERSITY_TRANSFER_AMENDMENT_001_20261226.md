# R117 amendment 001 — runner setup defect and clean retry

Status: **AMENDMENT COMMITTED BEFORE ANY R117 MODEL FIT OR DEVELOPMENT SCORING**.

Attempt001 generated the registered train/dev task file, then the first `run-dev` invocation stopped during target-matrix setup with `AttributeError`: the R117 runner called `table_targets` on the R116 runner module, but that helper is defined in the R114 module nested inside R116. The failure occurred before any model fit, predictions, metrics, or development outcome was computed. The exact traceback summary and task-file hash are preserved at [attempt001](../results/r117_dfa_data_diversity_transfer_20261226_attempt001/run_attempt001.txt).

Amendment: compute the same target table directly from the already-built R110 outcome table using each row's catalog index. No target, model, seed, epoch, metric, contrast, threshold, or resource cap changes. Add this amendment's SHA-256 to R117 task and result metadata. Generate a separate attempt002 train/dev file and run directory; do not overwrite or reuse attempt001 outputs. Attempt002 uses the same preregistered data seed and deterministic sampling rule. Since attempt001 produced no model fit or scored output, the retry has no observed R117 model result to condition on.

The independent verifier remains unchanged in method: it independently rebuilds task labels and candidate sets, checks all predictions and model hashes, and recomputes paired intervals without loading models or importing the runner.
