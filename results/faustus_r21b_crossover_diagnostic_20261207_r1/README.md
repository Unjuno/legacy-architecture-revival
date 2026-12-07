# R21b saved-counter crossover diagnostic — attempt 001

Status: **DESCRIPTIVE POST-HOC ANALYSIS; NO TIMING RERUN** (2026-12-07).

## Question and method

The R21b equal-graph aggregate favors marker passing by about 3%, while the cumulative-workload sensitivity favors BFS by about 11%. This read-only diagnostic asks whether saved expansion/edge-attempt counters or per-stage timing measurements explain the degree-stratified crossover. It reads the committed `metrics.json` only; it does not regenerate graphs, rerun a timed method, or change the registered statistic.

## Results

| Background degree | M/Q mean state expansions | M/Q edge attempts | M/Q full-route ms per graph | Q/M latency |
|---:|---:|---:|---:|---:|
| 2 | 413 / 1,526 | 1,101 / 3,498 | 2.049 / 2.500 | 1.223 |
| 8 | 26,629 / 62,177 | 223,760 / 363,611 | 114.793 / 110.134 | 0.973 |
| 32 | 118,673 / 334,393 | 3,833,816 / 7,640,553 | 1,340.927 / 1,183.202 | 0.896 |

Q performs more instrumented state expansions and edge-transition attempts in every degree stratum, yet its measured route becomes faster at degrees 8 and 32. At degree 32, the saved component means show M's recognition phase at 1,046.7 ms vs Q's 885.2 ms, while M's final grouping/descriptor phase is 346.2 ms vs Q's 306.6 ms. The same direction appears at degree 8 but is much smaller. At degree 2, Q recognition is slower (0.774 vs 0.404 ms), while M's final phase is slower (1.236 vs 1.118 ms); the full route favors M.

This shows that operation counts alone are not a proxy for elapsed time in these Python implementations. The crossover is consistent with representation- and stage-specific costs, including Python object access, tuple/set operations, path-recognizer structure and output grouping. The saved counters do not isolate these causes, so no single cause is established. Stage timers are diagnostic and were not individually preregistered inferential outcomes; they must not be treated as causal decomposition or as architecture-independent complexity evidence.

## H / T / D / C / U

- **H:** Saved operation counts and stage timings can descriptively localize the R21b degree-dependent crossover.
- **T:** Group 60 archived inputs by degree; compare means of saved operation counts and the three archived component timers; summarize paired per-graph median route times.
- **D:** All 60 records are included; outputs remain descriptive; no new pass/fail or p-value is assigned.
- **C:** Counters omit interpreter-level costs, allocations and cache behavior. Component timers include implementation and Python representation choices. Correlation does not identify mechanism.
- **U:** Same synthetic data, same host and same implementation as R21b; no source-faithful KODIAK inference, learned representation, neural baseline, or historical-cause evidence.

## Reproduction

From repository root:

```bash
python scripts/analyze_faustus_r21b_crossover.py
```

The script uses only the Python standard library and writes `diagnostic.json`. It reports saved measurements without touching the original R21b archive.
