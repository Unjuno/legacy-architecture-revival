# R102 attempt 002 data-free runtime and memory projection

Status: **EXCEEDS_ORIGINAL_BUDGET; PASS_AFTER_AMENDMENT_002**. This is a synthetic in-memory implementation profile, not benchmark evidence. It created no registered attempt-002 graph files, labels, models, or confirmation outputs.

## Procedure and result

`python -m scripts.profile_r102_attempt002_budget --out results/r102_attempt002_budget_profile_20261207_r1/budget_profile.json` uses eight fit-shape graphs at reserved seeds 780001–780008, two per fit/development condition. It times one exact E/P loss-and-update epoch and a two-depth development pass, then a repeated full-route development timing harness over temporary input files. Three repeats are collected after warmup. It projects to 80 fit and 40 development graphs, ten paired models, 30 epochs per model, and adds a 1.25 safety factor. Runtime used deterministic CPU operations and one thread under a cgroup quota of four CPUs.

The estimate is 15,487.81 seconds before and 19,359.77 seconds after the safety factor. It exceeded the registered 14,400-second cap. Amendment 002 raises the pre-data aggregate cap to 22,000 seconds, leaving about 2,640 seconds above the safety-adjusted projection. The estimate assumes all 30 epochs for every model; early stopping may reduce it. The registered run still stops at the amended cap and preserves all partial results.

The separate six-condition K=16 shape probe measured medians between 0.06 and 0.90 seconds. Maximum process RSS was 1,460,796 KiB (about 1.39 GiB) against a 16 GiB cgroup memory limit, below the limit after reserving 20% headroom. This is the profile process peak, which includes PyTorch and probe setup; it is not an isolated inference-method memory comparison. Hardware, software, dtype, thread, and backend details are preserved in `environment.json`.

## Reproduction and limits

The raw measurements and condition-level timings are in `budget_profile.json`; environment details and source/archive checksums are in `environment.json` and `SHA256SUMS`. Reproduction requires the same Python/PyTorch/NumPy stack, CPU, quota, and backend. Timing variance is visible in the three raw repeats. The projection is an estimate for experiment planning only, not an observed aggregate training run and not a speed or efficiency result.
