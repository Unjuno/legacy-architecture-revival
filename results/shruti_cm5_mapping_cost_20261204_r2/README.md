# SHRUTI-CM5 mapping/traffic proxy r2

Status: **MAPPING_AUDIT_PASS** and **MAPPING_TRADEOFF_PASS** for the registered synthetic placement proxy only. This is not a CM-5 replication, runtime speed comparison, H1/H2 result, confirmatory H3 result, or historical-causation test.

## Question and decision

The 1994 report says SHRUTI-CM5 randomly assigned predicate/concept ownership, placed facts and is-a links with their corresponding owners, and placed rules with the consequent predicate. It also discusses predicate co-location as a possible way to reduce communication, with load-balance costs. This screen isolates that placement tradeoff over 20 generated unary-rule theories, 512 queries per theory, and logical partition counts 4, 8 and 16. The 60 paired seed/partition cells compare source-inspired random predicate placement with connected-component co-location. A degree-weighted greedy mapping is reported as an additional project baseline.

The preregistered criterion passes in **60/60 cells**: random placement has a lower max/mean logical work ratio and more cross-owner activation messages than component co-location. Mean ratios over 60 cells were 1.81 for random, 9.33 for component co-location, and 1.35 for degree-greedy. The component method generated zero cross-owner messages by construction. Random placement averaged 25,495 cross-owner activations per cell; degree-greedy averaged 26,697. This supports a narrow load/traffic tradeoff in the generated graph family. It does not show that random placement is faster; the greedy baseline achieved better balance while sending slightly more messages than random in this metric.

| Logical partition count | Mean co-location minus random max/mean ratio | Mean random cross-owner activations | Mean co-location cross-owner activations |
|---:|---:|---:|---:|
| 4 | 2.69 | 22,408 | 0 |
| 8 | 6.19 | 26,089 | 0 |
| 16 | 13.68 | 27,989 | 0 |

## Audit and reproduction

The run produced **92,160** per-query rows across 20 theories × 3 partition counts × 3 mapping methods × 512 queries. The independent verifier recomputed all queries and traces, checked answers against a separately implemented bounded bottom-up closure, regenerated each input, verified all summary aggregates, and checked all four raw SHA-256 entries. It reports `MAPPING_AUDIT_PASS`, zero failures, and the frozen tradeoff gate `MAPPING_TRADEOFF_PASS` for all 60 paired cells. The verifier records its output separately in `verification.json`; `ANALYSIS_SHA256SUMS` covers that record and the derived analysis/report.

Logical partition work adds one unit per predicate visit and rule check and one per cross-owner message delivery. A reported active-message payload upper bound is 16 bytes per such message, derived from the historical CMAML limit; actual payload contents were not reconstructed. The runner is a single-process Python simulation, so its 6.29 s wall time and 102,192 KiB peak RSS are descriptive only and are not hardware-performance evidence.

Reproduce with the frozen runner commit `da6a41e28228794dad2b78f335f903e2c2ee6baa`:

```bash
python experiments/shruti_cm5/mapping_cost.py \
  --run results/shruti_cm5_mapping_cost_20261204_r2 \
  da6a41e28228794dad2b78f335f903e2c2ee6baa
python scripts/verify_shruti_cm5_mapping_cost.py \
  --run results/shruti_cm5_mapping_cost_20261204_r2
```

The first r1 attempt and its failure are preserved at [r1](../shruti_cm5_mapping_cost_20261204_r1/README.md). Protocol and source rationale: [`research/R3_SHRUTI_CM5_MAPPING_COST_PLAN.md`](../../../research/R3_SHRUTI_CM5_MAPPING_COST_PLAN.md). Historical implementation details: [`research/R3_SHRUTI_PRIMARY_SOURCE_AUDIT.md`](../../../research/R3_SHRUTI_PRIMARY_SOURCE_AUDIT.md).
