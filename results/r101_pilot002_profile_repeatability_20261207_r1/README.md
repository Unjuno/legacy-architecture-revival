# R101 pilot 002 clean-head profile repeatability screen 001

Status: **`PASS_BUDGET_UNSTABLE`.** All five data-free smoke runs passed mechanics and stayed under the 14,400-second projected CPU cap, but the predeclared sample-CV stability threshold of 10% was exceeded (10.80%). This is a same-host feasibility microprofile, not actual training runtime or scientific H1/H2/H3 evidence.

## H / T / D / C / U

- **H:** Five sequential clean-head runs of the same short training/development microprofile will each project ≤14,400 CPU seconds and yield sample CV ≤10%.
- **T:** Run the frozen smoke five times in sequence on one host and one clean commit. Each run audits the 192 registered probes; then run the production-labeler parity script once. Preserve each raw report.
- **D:** `PASS_STABLE_PREFLIGHT` requires five mechanics PASS results, same clean source commit and implementation hashes, every projected total ≤14,400, and sample CV ≤10%. If all remain under cap but CV exceeds 10%, report `PASS_BUDGET_UNSTABLE`; any mechanics failure or over-cap projection is `FAIL_BUDGET`.
- **C:** The five runs are consecutive and share CPU/cache/frequency state. They are not independent samples of future system load. Each is a short in-process microprofile extrapolated to nine fits, not nine executed fits.
- **U:** One host, one day, five runs; no confidence interval. Actual wall time depends on future load, clock, thermal state, and runtime scheduling. Passing this profile cannot authorize registered data generation; exact-source independent review remains a separate prerequisite.

## Results

All reports came from the same clean source commit `9eda040e2e44a64ae93c9fe4b0decbc470a2b0b6` and identical implementation hashes. Every report had `working_tree_dirty: false`, passed the data-free schema/budget gate, and wrote zero rows, labels, or fits. The separate nine-fixture production-labeler RNG parity check also passed.

| Run | Projected CPU seconds | Within 14,400 s |
|---:|---:|:---:|
| 1 | 11,037.14 | Yes |
| 2 | 10,871.79 | Yes |
| 3 | 9,838.78 | Yes |
| 4 | 8,325.68 | Yes |
| 5 | 10,330.67 | Yes |

Summary: mean 10,080.81 s; sample standard deviation 1,088.77 s; sample CV **10.80%**; median 10,330.67 s; range 8,325.68–11,037.14 s. Thus the budget screen is `PASS_BUDGET_UNSTABLE`: all individual projections are below the cap, but the predeclared repeatability criterion fails. No confidence interval was computed.

This five-run set is separate from the four earlier Amendment 011-era profile reports, which differ in worktree/runtime conditions and are not pooled into this CV. The older attempt 014 projection is excluded because it predates Amendment 011 and the corrected probe-order discrepancy; see the [profile-count erratum](../../research/R101_PROFILE_COMPARABILITY_CORRECTION_20261207.md).

## Reproduction

From repository root, use a new output location for each run:

```bash
PYTHONPATH=. python scripts/smoke_r101_teacher_pilot002.py \
  --report /tmp/r101_pilot002_profile_repeatability_001_runNN.json
```

After five sequential runs:

```bash
PYTHONPATH=. python scripts/test_r101_teacher_pilot002_label_rng.py
```

Raw JSON outputs are `run01.json` through `run05.json`; [summary.json](summary.json) records all input statuses, source hashes, and aggregates. [run_stdout.txt](run_stdout.txt) and [label_rng_smoke.log](label_rng_smoke.log) preserve concise console output. No task rows, labels, fits, or predictions were generated. H1/H2/H3 remain `NOT_RUN`; the source-review gate remains closed.
