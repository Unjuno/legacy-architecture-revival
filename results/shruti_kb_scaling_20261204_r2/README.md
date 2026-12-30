# SHRUTI-inspired KB-size scaling diagnostic — r2

**Status: PASS for the registered operation-count scaling gate; INCOMPLETE for the end-to-end cost boundary.** Independent verification confirms 18,000 explicit predictions and oracle labels, all 30 regenerated theory variants, operation counts, protocol-5 serialized index sizes, and all four raw hashes. The preregistered operation-count thresholds pass for all three seeds. However, the runner does not read the saved KB JSON during the measured path, so input serialization/load/parse cost is absent. Do not treat r2 as a complete end-to-end efficiency result; r3 will measure that boundary.

## Protocol and reproduction

See [preregistered plan](../../research/R3_SHRUTI_KB_SCALING_PLAN.md), [runner instructions](../../experiments/shruti_cm5/kb_scaling_README.md), frozen runner commit `1124943bf3d7aa8185f50f6c40f257847d71d7f5`, independent verifier `scripts/verify_shruti_kb_scaling.py`, and paired query-bootstrap analyzer `scripts/analyze_shruti_kb_scaling.py`.

```bash
python experiments/shruti_cm5/kb_scaling.py \
  --run results/shruti_kb_scaling_YYYYMMDD_r2 \
  1124943bf3d7aa8185f50f6c40f257847d71d7f5
python scripts/verify_shruti_kb_scaling.py --run results/shruti_kb_scaling_20261204_r2
python scripts/analyze_shruti_kb_scaling.py --run results/shruti_kb_scaling_20261204_r2
```

`SHA256SUMS` covers the four raw runner outputs. `ANALYSIS_SHA256SUMS` separately covers the derived bootstrap and independent-verifier JSON outputs.

## Registered result

The three-seed × 40-query disjoint-namespace primary condition passes the operation-count gate exactly:

- Indexed backward candidate examinations: 80 at N=0 and 80 at N=131,072 for each seed (**1.00×**, threshold ≤1.25×).
- Unindexed full-rule scan examinations: 412→6,422,940 for every seed (**15,589.66×**, threshold ≥10×).
- All 18,000 predictions match the independently recomputed bounded full-closure expectation; 30 theory variants and all source archive checksums validate. The verifier reports `SCALING_AUDIT_PASS`, zero failures.

## Runtime and setup observations

Median query latency in microseconds, median across three theory seeds; each cell is a median over 40 query IDs and five repetitions:

| N distractor objects | Disjoint indexed | Disjoint scan | Adjacent indexed | Adjacent scan | Bottom-up lookup after closure |
|---:|---:|---:|---:|---:|---:|
| 0 | 1.61 | 2.13 | 1.74 | 2.15 | 0.18 |
| 1,024 | 1.71 | 66.04 | 75.28 | 120.82 | 0.19 |
| 8,192 | 2.04 | 667.71 | 677.13 | 1,108.14 | 0.19 |
| 32,768 | 2.61 | 2,860.44 | 2,815.67 | 4,753.90 | 0.20 |
| 131,072 | 3.95 | 11,346.97 | 14,041.16 | 24,847.86 | 0.22 |

The operation-count result does not imply constant latency: in the disjoint case indexed median latency rises about 2.45× as the fact set grows. In the adjacent case, same-predicate ground-rule fanout raises indexed latency to about 14 ms/query. At maximum disjoint N, the protocol-5 indexed rules+fact-set serialization is 5,341,232 bytes and index construction takes 0.158–0.175 s across seeds. Bottom-up closure takes 0.695–0.797 s there; its cached membership query is about 0.21–0.22 µs. These costs have different amortization behavior and are not an optimized Datalog comparison.

The paired query bootstrap at maximum disjoint N gives indexed/scan median-latency ratios 0.00035–0.00036 across seeds, with 95% percentile intervals approximately [0.00032, 0.00051]. This resamples 40 fixed query IDs and describes only within-workload timing variation, not population-level uncertainty.

Whole-suite wall time: 48.54 s; peak RSS: 555,980 KiB. The suite retains all 30 generated KBs and timing rows, so this is not per-KB peak memory. Runtime: CPython 3.12.14, Linux 6.18.64, five logical CPUs, affinity 0–4; CPU model unavailable.

## Limits and next step

This demonstrates an index/query-plan effect on a synthetic subset, not a SHRUTI architecture advantage. The scan baseline is intentionally unindexed; bottom-up is a simple set-based closure, not a tuned Datalog engine. No learned representation, H1/H2, final H3, CM-5 hardware, power, multi-instantiation circuit, or historical-causation claim is tested. The r2 timing excludes reading/parsing saved theory input and does not isolate per-KB RSS; an r3 protocol amendment will measure JSON write/read/parse and the end-to-end path before any efficiency conclusion. r1 remains preserved as an earlier incomplete archive.
