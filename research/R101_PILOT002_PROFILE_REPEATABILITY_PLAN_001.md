# R101 pilot 002 clean-head profile repeatability plan 001

Registered: 2026-12-07 before the five repeated measurements. Status: **PLAN FROZEN; NOT_RUN.** This is a data-free runtime-feasibility screen only; it is not part of the scientific H1/H2/H3 evidence.

## H / T / D / C / U

- **H:** Repeated clean-head execution of the same short training/development microprofile will yield projected nine-fit CPU time with sample coefficient of variation (CV) ≤10%, and all five projected totals will remain within 14,400 CPU seconds.
- **T:** On the same Linux host, Python/Torch environment, single-thread CPU backend, clean Git head, and frozen R101 source hashes, run `scripts/smoke_r101_teacher_pilot002.py` five times sequentially. Store each JSON report under a unique output path and do not run unrelated CPU-intensive jobs concurrently. Run the production-labeler nine-fixture parity check once after the five timed calls. No inputs or targets are loaded from disk.
- **D:** `PASS_STABLE_PREFLIGHT` only if all five smoke runs return `PASS_DATA_FREE_SCHEMA_AND_BUDGET`, all five reports record the same source commit and `working_tree_dirty: false`, all implementation SHA-256 values are identical, every projected total is ≤14,400 CPU seconds, and sample CV (sample SD / mean) is ≤10%. `PASS_BUDGET_UNSTABLE` if all five pass and remain within the cap but CV >10%. `FAIL_BUDGET` if any run exceeds 14,400 or the smoke/parity gate fails. Preserve all five outcomes, including partial/error reports; do not rerun a failed slot under the same run ID.
- **C:** Five immediate runs may share CPU frequency/cache state and are not independent draws from future host load. The profiled workload is an in-process microbenchmark, not nine real fits. A pass does not guarantee completion in four wall-clock hours or establish throughput/energy/architecture advantage.
- **U:** The sample is small and from one host/day. CV is descriptive, with no CI. Different machines, load, clocks, thermal state, Python/Torch build, filesystem, or scheduling may change the estimate. Data generation still requires independent source review, regardless of this result.

## Frozen environment and reproduction

- Source implementation files and expected SHA-256 values are taken from attempt 017's archived JSON and must match on every run.
- Primary profile: CPU, one intra-op and one inter-op thread, same cgroup quota, same Python/PyTorch/NumPy environment, five runs in sequence.
- Output names: `/tmp/r101_pilot002_profile_repeatability_001_run01.json` through `run05.json`; archive the exact reports, a run log, summary analysis, and checksums to a new immutable result directory.
- Label parity command: `PYTHONPATH=. python scripts/test_r101_teacher_pilot002_label_rng.py`. It is required once; its execution time is not part of the five profiles.
- The plan is exploratory. No task rows, labels, fits, predictions, or scores may be written. H1/H2/H3 remain `NOT_RUN`.

## Prior-profile correction

Only four existing profiles are from the Amendment 011-era series: attempt 015 run 01/02, attempt 016, and attempt 017. Attempt 014 is excluded because it predates Amendment 011 and contained the subsequently corrected probe-order discrepancy. See [profile-count erratum](R101_PROFILE_COMPARABILITY_CORRECTION_20261207.md). The five repeated measurements defined here will be the first same-head sequential set; do not pool its CV with those earlier runs.
