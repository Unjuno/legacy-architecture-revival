# R84 amendment 002: warm-up and isolated exec workers

Registered 2026-12-07 before any R84 data generation, training, prediction, or timing. This amendment clarifies process startup needed to meet both warm-cache and isolated-RSS requirements; it does not change model, workload, outcomes, or decision thresholds.

## Reason

The original instruction to warm a route and then measure it in a fresh process conflicts with process-local runtime/cache state. A fresh exec process cannot inherit warmed Python/NumPy state, while timing in the warm-up process contaminates isolated peak RSS with artifacts from the other route.

A later environment inspection found `/proc/<pid>/status` with `VmHWM`, allowing the measured process's own high-water RSS to be read without inheriting a parent process's prior high-water mark. The earlier fork approach and an in-worker polling thread were withdrawn before any data generation. The worker now pauses after timing; the parent samples VmHWM and then releases it, so sampling does not consume worker CPU during the measured path. A synthetic three-model-seed route harness passed; VmHWM and in-process `ru_maxrss` differed by 1,032–1,464 KiB under the 2,048 KiB consistency tolerance.

## Amendment

- Run development-only warm-up for both routes before confirmation to validate dispatch and exercise the OS file/page cache. Do not claim Python heap or CPU-cache state persists across exec.
- Launch each measured route in a fresh exec subprocess with one thread. After the request, keep the worker alive until the parent reads `/proc/<pid>/status` `VmHWM`; then release it and preserve that value as worker peak RSS. Cross-check against `resource.getrusage(RUSAGE_SELF).ru_maxrss` from inside the process. Sampling must not run concurrently on the worker CPU.
- Start full-path timing before process launch if the deployment includes process startup, or report startup separately and keep it excluded consistently for both routes as the frozen protocol currently defines. Report model loading separately as already preregistered.
- Alternate route order across repeats and record process IDs, exec policy, PIDs, output/timing hashes, and RSS consistency tolerance.
- If `VmHWM` or the internal cross-check is unavailable or inconsistent, mark memory `NOT_MEASURED` and do not claim the full H3 pass.

This approach removes inherited-process RSS ambiguity. Development warm-up does not preserve process-local caches across exec; it establishes a warmed OS file/page-cache environment only. Record that limitation and avoid calling it warmed Python state.

## Decision and preservation

No data or measurements existed when this amendment was updated. All thresholds and hypotheses remain unchanged.
