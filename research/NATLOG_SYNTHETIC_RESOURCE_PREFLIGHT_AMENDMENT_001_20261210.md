# Data-free resource preflight amendment001

Date: 2026-12-10. This amendment records a measurement-tool deviation discovered before interpreting resource results. The original plan requested `/usr/bin/time` and one fresh process per arm/seed for peak RSS. `/usr/bin/time` is unavailable in the environment. The first completed profile grouped work in a single child, so its cumulative `RUSAGE_CHILDREN` value cannot provide per-arm peak RSS. That run is retained as `PARTIAL_PASS_TIMING_ONLY` in attempt001; it does not satisfy the original RSS isolation/replay condition.

## Amended procedure

- Keep the same frozen synthetic workload, sizes, seeds, threads, parser, and lookup sizes from the registration.
- Launch dense and sparse fit for each seed in a fresh Python process. Each worker records `resource.getrusage(RUSAGE_SELF).ru_maxrss`; the parent captures JSON and wall time. Launch parser profile in a separate fresh process and record its own RSS.
- Run lookup in its own fresh process and record shallow container sizes separately from total process RSS.
- Preserve attempt001 unchanged. The amended attempt is `attempt002`; any new mismatch or run error is preserved as a failed result.
- This remains an exploratory synthetic profile. It cannot estimate MiniLM extraction, real WordNet search, H1 task coverage or total experiment cost.

The amended diagnostics are narrower but meet per-arm RSS isolation. Report process startup/import cost as part of each measured fit worker wall time only if the wrapper captures it; the fit's internal `seconds` field continues to exclude worker import/startup. Do not call either quantity WHiC fit time.
