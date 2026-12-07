# R84 experiment implementation

This implementation follows [the preregistration](../../research/R84_MULTISTEP_MARKER_H3_PLAN.md) and its [confirmation input/gold separation amendment](../../research/R84_AMENDMENT_001_CONFIRMATION_SEPARATION.md), [exec measurement amendment](../../research/R84_AMENDMENT_002_WARM_CACHE_WORKERS.md), and [Torch version amendment](../../research/R84_AMENDMENT_003_TORCH_VERSION.md). No R84 data have been generated yet. The current scripts are a mechanics/development-screen implementation draft; they are not the complete frozen experiment runner.

## Frozen sequence

1. Generate only fit/development data into a new immutable archive with `generate_data.py --stage fit_dev --out results/r84_fit_dev_YYYYMMDD_r1 --code-lock <frozen-lock.json>`.
2. Run `verify_data.py --archive <archive> --code-lock <frozen-lock.json> --report <archive>/independent_audit.json`.
3. Train three fixed MLP seeds with `train_mlp.py --fit <archive>/fit.jsonl --out <new-model-dir>`.
4. Run the development adequacy gate with `run_dev.py --fit <archive>/fit.jsonl --dev <archive>/dev.jsonl --models <new-model-dir> --out <new-dev-dir>`; independently replay with `verify_data.py --archive <archive> --code-lock <frozen-lock.json> --models <new-model-dir> --dev-results <new-dev-dir>`.
5. Do not generate confirmation unless independent data/oracle checks pass and all three registered MLP seeds reach 95% development accuracy. Any failure is preserved and confirmation stays unopened.

The scripts pass code-only fixtures but remain under final implementation review. Do not generate data until all scripts, manifests, and this protocol are committed with the same code lock.

Confirmation uses a fresh exec worker and samples `/proc/<pid>/status` `VmHWM`, cross-checking the worker's `ru_maxrss`. The synthetic harness passed this check. A static import check also confirms that the timed confirmation worker does not import PyTorch; inference uses only NumPy.
