# RAMS H1 preregistration Amendment 007 — distinguish wall time from CPU time

Date: 2026-12-08. Registered before the corrected CPU-accounting repeat and before any full model fit. This amendment corrects a reporting ambiguity in Amendment 006's profile: its route timers used `time.perf_counter()` elapsed wall time but the output field called the extrapolation `projected_full_cpu_seconds`.

## Frozen accounting

- For the same 64-record train-only reservoir sample (seed 4508), exact A one-pass and B one-micro-epoch routes, report both elapsed wall time (`time.perf_counter`) and process CPU time (`time.process_time`) separately. No dev/test member, quality metric, or model-evaluation route is introduced.
- The primary budget unit remains CPU-seconds. Project process CPU work with the Amendment 006 formula, substituting measured A/B process CPU seconds for the previously used wall seconds, then add the registered 1,200 CPU-second fixed allowance. Apply the 21,600 CPU-second cap and 12-GiB peak-RSS cap. No seeds or epochs may be removed to meet the cap.
- Also report the corresponding wall-time projection using the same formula, explicitly labelled elapsed time. It is descriptive and does not substitute for the CPU budget gate.
- If the projected CPU work or RSS exceeds its registered limit, do not start the full fit. If it passes, the existing registered three-seed fit may proceed; no other H1 decision rule changes.

## Record correction

Attempt 002 remains immutable as the first successful 64-record route profile and its exact wall-time measurement. Its output field named `projected_full_cpu_seconds` was calculated from elapsed seconds, so Amendment 007 reclassifies that quantity as a **wall-time projection**, not a measured CPU-time projection. The attempt's wall-time projection exceeds 21,600 seconds, which is a separate practical runtime warning, but the exact CPU-second gate will be decided only by the Amendment 007 repeat. Preserve the original result and archive the corrected accounting as a new attempt; do not rewrite the raw output or claim a process-CPU value that was not measured.

This amendment changes only resource accounting. It does not modify the task, labels, sample, models, seeds, quality gates, or test-access policy. The already-opened 64 train sample remains excluded from quality evaluation.
