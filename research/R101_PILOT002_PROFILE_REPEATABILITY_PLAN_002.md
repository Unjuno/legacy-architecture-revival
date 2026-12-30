# R101 pilot 002 longer-window profile plan 002

Plan frozen in the working session before measurement and committed together with the implementation on 2026-12-07. Git independently establishes pre-measurement commitment, but not the intra-session ordering of plan versus implementation; see [registration-timing amendment 002](R101_PILOT002_PROFILE_REPEATABILITY_AMENDMENT_002.md). Status: **PLAN FROZEN; NOT_RUN.** This is a data-free timing-measurement study only. It does not change pilot 002's registered source/data gates or any H1/H2/H3 hypothesis.

## H / T / D / C / U

- **H:** Increasing each training/development timing window from 3 to 30 repeated steps will produce five same-clean-head projected CPU totals with sample CV ≤10%, all at or below 14,400 seconds.
- **T:** Run the separate `scripts/profile_r101_teacher_pilot002_long.py` five times sequentially on one clean head. Each run performs the same 192-probe schema audit, then measures 30 training steps and 30 development steps on the same in-memory fixture shapes and collator used by the frozen smoke. Verify collator tensor equivalence and finite query-head gradients in every run. Run the production-labeler parity command once after the five profiles.
- **D:** `PASS_STABLE_MICROPROFILE` only if all five reports have the registered mechanics PASS, identical clean source commit and implementation hashes, all projected totals ≤14,400 CPU seconds, and sample CV ≤10%. If all totals are within cap but CV exceeds 10%, report `PASS_BUDGET_UNSTABLE`; any failed mechanics check or over-cap projection is `FAIL_BUDGET`. Do not compare significance or change the threshold after measurement.
- **C:** This is a repeated microprofile of one in-memory graph shape and a short sequence of optimizer steps; it is not nine 60-epoch model fits, end-to-end inference, a throughput benchmark, or an independent sample of future host load. Repeated timing windows share CPU/cache/frequency state.
- **U:** One host/day, five runs, no confidence interval. A lower CV would support only the measurement procedure's repeatability on this host. It cannot establish actual four-hour runtime under a future load or bypass independent source review.

## Frozen protocol

- Use Python 3.12.14, PyTorch CPU backend, one intra-op and inter-op thread, same cgroup quota, FP32, and the existing fixed eight-graph/160-query in-memory shape.
- Each measured run executes exactly 30 optimizer train steps and 30 inference development steps; estimate CPU seconds per step by mean process CPU time over those repetitions. The registered projection is `54,000 × (mean_train_step + mean_dev_step)` CPU seconds.
- Model and NumPy seeds are fixed at 1,904,041 per run; each process starts fresh. The five reports must record identical frozen implementation hashes and a clean source commit.
- Run IDs and outputs: `/tmp/r101_pilot002_profile_repeatability_002_run01.json` through `run05.json`. Do not overwrite or rerun a failed run under the same ID; preserve all partial/error outcomes.
- After all five, run `PYTHONPATH=. python scripts/test_r101_teacher_pilot002_label_rng.py` once. No task inputs or targets are read. No rows, labels, fits, predictions, or scores may be written.

This plan follows `PASS_BUDGET_UNSTABLE` in [repeatability screen 001](../results/r101_pilot002_profile_repeatability_20261207_r1/README.md). Screen 001 remains a separate immutable result. Even a stable result here cannot authorize task data generation; exact-head independent source review remains required.
