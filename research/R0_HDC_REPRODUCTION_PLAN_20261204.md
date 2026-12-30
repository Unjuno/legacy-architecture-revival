# R0 HDC digits reproduction attempt

Status: **protocol recorded before rerun; execution reproduced exactly** (2026-12-04). This is a reproduction of the previously inspected digits pilot, not an independent confirmation or a new split. The preregistered procedure and pre-run amendments are retained below; the observed result is summarized in the post-run note.

## H/T/D/C/U

- **H:** The archived HDC digits runner will execute on the same sklearn `load_digits` data and fixed stratified split (`test_size=0.25`, `random_state=2026`) with seeds 11, 22, 33 under a CPU-only PyTorch 2.10.0 + NumPy 2.3.5 + scikit-learn 1.8.0 environment, and regenerate complete predictions/metrics without code changes.
- **T:** Use the committed runner `experiments/hdc_digits/hdc_revival.py`, source SHA-256 `24bc8159217db8d497b4de483f58275b0584d00c3dd22d9b244c503a3a8d1315`; bundled scikit-learn digits only; no network data and no hyperparameter changes. Run all seven registered A–G methods, three fixed training seeds, clean/noisy/shifted accuracy, teacher agreement, model bytes, and batch-1/batch-128 timings. The first attempted launch (`run_01/`) failed before the experiment process started because `/usr/bin/time` is absent; preserve its shell log. The actual reproduction uses a fresh immutable directory `results/hdc_digits_reproduction_20261204/run_02/`.
- **D:** **REPRODUCED** only if the command completes all three seeds, output verifier passes, and clean predictions/labels/test indices match the archived pilot exactly for every method and seed. If code fails or any prediction differs, status is **DIVERGED** and all output/logs are retained. Timing similarity is reported descriptively and is not part of exact reproduction because hardware/runtime CPU details may differ. If dependency/network acquisition fails, status is **NOT_RUN** with exact cause.
- **C:** The historical run records Python 3.13.5; this environment provides Python 3.12.14. Even with matching package versions and exposed CPU family, ABI/kernel/compiler and CPU clock conditions can change numeric training trajectories and latency. The historical JSON omits test predictions for noisy and shifted inputs, so those aggregate metrics cannot be independently recomputed from its archive. Original model byte accounting excludes peak RSS and some runtime allocations.
- **U:** One fixed public bundled dataset/split and three training seeds, already inspected; no confirmatory statistical claim. Timing rerun estimates are CPU/environment-specific; energy and peak process memory are not registered. A reproduction attempt cannot establish H1, H2, broad H3, or historical causation.

## Frozen environment and commands

- Expected runtime: Python 3.12.14, `torch==2.10.0+cpu`, `numpy==2.3.5`, `scikit-learn==1.8.0`, `scipy==1.17.0`, `threadpoolctl==3.6.0`; one CPU thread. Use the PyTorch official CPU wheel index and install only into an external temporary target directory, not the project environment.
- Hardware observed before run: Linux x86_64 cloud container, 5 exposed CPUs, approximately 17 GiB RAM. CPU clock pinning is unavailable/not attempted.
- Run in a clean output directory and capture `/usr/bin/time -v` output alongside the runner's manifest. Do not overwrite the historical archive or an existing run.
- Check the archived-run hashes before comparison; record complete source/environment hashes and exact dependency installation/run commands.

## Pre-run environment amendment (2026-12-04)

The selected container has no `/usr/bin/time` executable. Before invoking the runner, replace only that wrapper with a Python standard-library `subprocess` launcher that captures stdout/stderr, monotonic wall time, and `resource.getrusage(RUSAGE_CHILDREN).ru_maxrss`; retain the launcher's source, output log, and measurement file in the new run directory. The model code, inputs, seeds, and metrics are unchanged. The launcher reports process peak RSS (not system peak RSS); Linux reports `ru_maxrss` in KiB. If this measurement is unavailable, preserve runner stdout and mark peak RSS missing.

The initial shell invocation to `run_01/` returned the missing-executable error before starting Python; no `hdc_revival_results.json` was written and no model/data scoring occurred. Preserve that failed launch log and use `run_02/` for the reproduction so no output is overwritten.

## Post-run outcome (2026-12-04)

The reproduction in `run_02/` completed in 42.616 seconds, with child peak RSS 430,324 KiB. The same labels and test indices were used; all 21 method/seed rows and all 9,450 clean per-example predictions match the historical JSON exactly, as do the saved aggregate noisy/shifted accuracies, teacher agreement, and model byte counts. The result verifier and both run checksum sets pass. Therefore D is **REPRODUCED** for the fixed split. Batch-1 medians shifted versus the archived run; cross-run timing similarity is descriptive because CPU clocks are not pinned. This does not test a new split, H1/H2/broad H3, or historical causation. The raw records and interpretation are archived at [R0 reproduction results](../results/hdc_digits_reproduction_20261204/README.md); run_01 retains the failed pre-run launch and run_02 the actual reproduction.

## Comparison boundary

The primary audit is exact prediction/label/index reproduction across all A–G systems and seeds. Report accuracy, noise/shift metrics, agreement, model bytes, and latency as recorded. Differences or matches do not validate all HDC deployments. The archived result that distilled MLP alone is faster/smaller and at least as accurate on this dataset remains a task-specific observation; no result is to be described as a general HDC advantage.
