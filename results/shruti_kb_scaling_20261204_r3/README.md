# SHRUTI-inspired KB-size scaling diagnostic — r3

**Status: SCALING_DIAGNOSTIC_PASS for the preregistered synthetic operation-count hypothesis, with the saved-input path and route costs now included.** Independent verification passes all 30 theories, 18,000 explicit predictions, operation counts, protocol-5 index sizes measured from the exact parsed archive graph, route-cost arithmetic and source checksums. The first verifier version falsely failed 30 pickle-size checks because it rebuilt equal theories as new Python objects; the failure was reproduced and preserved in `verification_pickle_mismatch.json`. Protocol-5 pickle memoizes aliases, so equal object values may serialize to different lengths when reference sharing changes. The corrected verifier uses the saved input object graph for size reconstruction and reports zero failures. Both the initial failure and correction remain in the analysis manifest.

## Registered protocol and reproduction

See [preregistered plan](../../research/R3_SHRUTI_KB_SCALING_PLAN.md), [runner instructions](../../experiments/shruti_cm5/kb_scaling_README.md), frozen runner commit `e389342ad2537dbd82360151c339d339b98fa019`, independent verifier `scripts/verify_shruti_kb_scaling.py` and query-bootstrap analyzer `scripts/analyze_shruti_kb_scaling.py`.

```bash
python experiments/shruti_cm5/kb_scaling.py \
  --run results/shruti_kb_scaling_YYYYMMDD_r3 \
  e389342ad2537dbd82360151c339d339b98fa019
python scripts/verify_shruti_kb_scaling.py --run results/shruti_kb_scaling_20261204_r3
python scripts/analyze_shruti_kb_scaling.py --run results/shruti_kb_scaling_20261204_r3
```

`SHA256SUMS` covers all raw runner outputs. `ANALYSIS_SHA256SUMS` covers the paired-bootstrap output, corrected verifier PASS record, and preserved first-verifier failure record.

## Operation-count result

The primary disjoint-distractor condition passes exactly for all 3 seeds:

- Indexed backward candidates: 80 at N=0 and 80 at N=131,072 (**1.00×**, gate ≤1.25×).
- Unindexed full-rule scan candidates: 412→6,422,940 (**15,589.66×**, gate ≥10×).
- All methods’ 18,000 observed predictions match the independent bounded full-closure oracle; the 30 generated theories match their registered deterministic inputs.

This isolates the benefit of predicate indexing/query direction in this synthetic setup. It does not establish a SHRUTI architectural advantage.

## Saved-input and end-to-end costs

The exact 30-theory JSON file is 61,384,214 bytes. Across the suite, theory generation took 2.765 s, JSON write/serialization 0.810 s, and JSON read+parse 1.681 s. After parse, maximum-N disjoint index construction took 0.158–0.175 s and serialized to 7,274,567 bytes; bottom-up closure took 0.695–0.797 s. Query latency remains sensitive to fact-set size and fanout:

| N distractor objects | Disjoint indexed | Disjoint scan | Adjacent indexed | Adjacent scan | Bottom-up lookup after closure |
|---:|---:|---:|---:|---:|---:|
| 0 | 1.80 µs | 2.21 µs | 1.98 µs | 2.39 µs | 0.12 µs |
| 1,024 | 1.72 µs | 70.83 µs | 81.15 µs | 131.88 µs | 0.13 µs |
| 8,192 | 2.32 µs | 612.38 µs | 672.87 µs | 1,109.27 µs | 0.13 µs |
| 32,768 | 3.51 µs | 2,455.78 µs | 2,729.56 µs | 4,494.65 µs | 0.15 µs |
| 131,072 | 4.40 µs | 11,449.61 µs | 11,828.26 µs | 19,832.66 µs | 0.16 µs |

These are medians across three fixed theories of the median over 40 queries and five repetitions. A paired query-ID bootstrap at maximum disjoint N gives indexed/scan ratios 0.00033–0.00039 across seeds, with 95% percentile intervals spanning approximately 0.00030–0.00059. The intervals describe within-workload timing variation only.

Including generation, JSON write/read+parse, per-KB method preparation, and the sum of the median 40-query batch costs across all 30 KB variants, the derived suite route totals were indexed backward **7.77 s**, unindexed scan **9.42 s**, and bottom-up closure+lookup **11.03 s**. This aggregate contains both strata and all sizes, so it is a benchmark-suite accounting result, not a per-query deployment latency claim. The bottom-up path has high setup cost and cheap repeated lookups; indexed search has the opposite amortization profile.

Whole-suite wall time was 47.56 s and peak process RSS was 892,156 KiB. The runner retained all input theories, parsed structures and result records; RSS is a suite-level peak, not isolated per-KB memory. Runtime: CPython 3.12.14, Linux 6.18.64, 5 logical CPUs, affinity 0–4; CPU model unavailable.

## Interpretation boundary and next work

This is a synthetic single-host algorithmic scaling result. The scan baseline is intentionally unindexed; bottom-up is a simple set-based closure, not an optimized Datalog engine. The study does not implement SHRUTI's temporal synchrony, multi-instantiation switch, multi-antecedent circuit or SPMD CM-5 algorithm. It uses no learned representation and tests no language task. H1/H2/final H3 and historical causation remain NOT_RUN. The result supports the conditional proposition that indexed query-directed execution avoids examining disjoint unrelated rules here, while latency still rises with fact-set size and same-predicate fanout. Next, compare against an adequately tuned lightweight symbolic/Datalog baseline and then test whether modern knowledge extraction improves a real licensed task without runtime teacher calls.
