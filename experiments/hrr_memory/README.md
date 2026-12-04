# HRR associative-memory screen

This experiment implements a narrow one-hop episodic recall task for Plate-style holographic reduced representations. The hypotheses, thresholds, episode sizes, seeds and resource rules are registered in [`research/R4_HRR_ASSOCIATIVE_MEMORY_PLAN.md`](../../research/R4_HRR_ASSOCIATIVE_MEMORY_PLAN.md).

Dependencies are the existing project requirements: NumPy, SciPy, scikit-learn and threadpoolctl. The runner forces a single CPU thread. Its development mechanics check does not generate the registered train/validation/test splits:

```bash
python experiments/hrr_memory/hrr_assoc.py --smoke
```

After the protocol and runner are committed, run the frozen experiment from the same commit with an empty dated output directory:

```bash
python experiments/hrr_memory/hrr_assoc.py --run results/hrr_assoc_memory_YYYYMMDD RUNNER_COMMIT_SHA
```

The runner refuses to execute with a dirty worktree, a mismatched commit SHA, or a nonempty result directory. It records synthetic episodes, per-example predictions, validation-selected MLP size, bootstrap intervals, timing, model/codebook bytes, per-worker RSS and environment details. The exact dictionary is a task-specific diagnostic upper bound. Generated examples are project-authored; no external dataset is used.

The first frozen run is **NOT_RUN** because its best MLP reached only 46.83% at the primary 16-fact validation condition; the test split was not generated. A validation-only follow-up raised this to 72.45% with 1,024 hidden units, still below the fixed 95% adequacy gate. See the preserved [initial run archive](../../results/hrr_assoc_memory_20261204/README.md), [validation tuning archive](../../results/hrr_assoc_validation_tuning_20261204/README.md), and [tuner](../../scripts/tune_hrr_mlp_validation.py). No confirmatory HRR-versus-MLP result is available.
