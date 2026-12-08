# Amendment 007 execution addendum: complete bootstrap timing and append-only attempts

Registered 2026-12-08 before attempt004 and before any registered data generation, model fitting, label access, or task scoring. This addendum records implementation findings from attempts001–003; it changes no task hypothesis, estimator, quality threshold, bootstrap draw count, seed, or dataset count.

## Preserved attempts and correction

- Attempt001 (`FAIL_PROFILE_MECHANICS`): unbound `audit` reference. No profile workload started. The report and exact runner snapshot are preserved.
- Attempt002 (`FAIL_PROFILE_MECHANICS`): the runner looked for H3 Q-cell counts in each generated world's scale object; the frozen generator stores those counts in the study specification. No profile timing was produced. The report and exact runner snapshot are preserved.
- Attempt003 completed the runtime profile and generated all 10,000 bootstrap replicates per cluster design, but code inspection found it did not compute the preregistered 2.5th/97.5th percentile bounds. It also did not separately time random H3 head initialization. Its raw report remains immutable and is classified as a partial budget profile, not a complete pass.

## H / T / D / C / U

- **H:** Completing percentile-bound calculation and measuring H3 head initialization will leave the complete projected study within the fixed compute/RSS caps.
- **T:** Keep attempt003's resource workload unchanged. In attempt004, compute `numpy.quantile(draws, [0.025, 0.975])` for both frozen 10,000-draw bootstrap workloads and time random H3-head initialization. Record only hashes of the dummy interval values, never numeric bounds. Preserve all earlier attempt directories.
- **D:** Only a complete, mechanically passing profile may be classified `PASS_REMAINING_PATHS_PROFILE_ONLY`; any unbounded route or margin-adjusted total above 21,600 CPU-seconds remains `UNCERTAIN`/`NOT_RUN_BUDGET_EXCEEDED` as appropriate. No task-quality inference is permitted.
- **C:** Quantiles and head initialization are small omitted operations but are measured to keep the full-path accounting explicit. The profile remains one-seed, synthetic, and CPU/backend-specific.
- **U:** No H1/H2/H3 task performance, teacher adequacy, extraction correctness, trained MLP behavior, overall efficiency, energy, or historical cause is tested.

Attempt004 reproduction command: `python scripts/profile_controlled_property_remaining_paths.py --report results/controlled_property_inheritance_remaining_paths_profile_20261208_attempt004/profile.json`. The profile data are synthetic only, use nonregistered seed 909091, and are deleted after the run.
