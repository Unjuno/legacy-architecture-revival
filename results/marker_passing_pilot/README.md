# Marker passing synthetic pilot (2026-12-03)

Status: exploratory mechanics check; **NOT_CONFIRMATORY**. Synthetic data only. This is not a reproduction of FAUSTUS, not a comparative architecture result, and not evidence about historical failure causes.

## Question and criteria

**H (narrow pilot):** On generated labeled graphs with guaranteed three-edge paths, marker-state traversal can retrieve each path. **T:** 3 generator seeds, 100 queries per seed, two exact graph traversal formulations. **D:** report exact-match accuracy and traversal work; no superiority threshold was preregistered because the two formulations are not distinct historical architectures. **C:** the generator inserts a query-specific relation label for every hop, making the task mechanically easy and ensuring every query is positive. **U:** only 300 synthetic queries, three seeds, no negative/ambiguous cases, and uncontrolled Python wall-clock timing.

## Results

| Method | Accuracy | Median edge examinations | Median latency (ns) |
|---|---:|---:|---:|
| Marker-state BFS | 1.000 | 17 | 1,753 |
| Layered BFS | 1.000 | 17 | 1,201.5 |

Both methods return the guaranteed path in all 300 cases and examine the same median number of edges. The observed timing difference is not interpretable as an architecture advantage: these are two Python formulations of the same labeled-path traversal and timing was not controlled. The pilot does not evaluate a FAUSTUS path-shape recognizer, KODIAK representation, inference agenda, learned knowledge extraction, an encoder, or an end-to-end deployment path. It therefore cannot assess H1/H2/H3.

## Reproduction

From repository root:

```bash
python experiments/marker_passing_pilot/run_pilot.py --out results/marker_passing_pilot/reproduction --seeds 17 29 43
```

The output path must not already exist. Pure Python; no third-party dependencies. Raw per-query records, summary, and run manifest are preserved under `run_20261203/`. Hardware and OS were not captured in the first run, so latency is retained only as raw exploratory measurement and should not be compared across machines.
