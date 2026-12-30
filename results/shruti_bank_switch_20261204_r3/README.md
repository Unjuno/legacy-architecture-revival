# SHRUTI bounded bank/switch mechanics screen — complete-ledger rerun

**Status: BANK_AUDIT_PASS for the registered finite mechanics semantics.** The independent verifier checks 576 query predictions, all 12 per-seed/k event ledgers, full ordered bank contents, active atoms, ignored activation identities and sources, duplicate-collapse identities and sources, ordered ground rule firing tuples, join/firing counts, full-capacity closure parity, and SHA-256 manifest. It reports zero failures.

## Protocol and reproduction

The preregistered protocol plus amendments are in [R3_SHRUTI_BANK_SWITCH_PLAN.md](../../research/R3_SHRUTI_BANK_SWITCH_PLAN.md). The exact runner source commit is `3ea2c6e37ca4fe8a5f936da427e270ab5eefd9f3`; the run was executed from that commit detached because the documentation branch had later commits. The immutable earlier r1 and r2 archives remain preserved as incomplete records and were not overwritten.

```bash
python experiments/shruti_cm5/bank_switch.py \
  --run results/shruti_bank_switch_YYYYMMDD_r3 \
  3ea2c6e37ca4fe8a5f936da427e270ab5eefd9f3
python scripts/verify_shruti_bank_switch.py
```

## Results

| k banks/predicate | Exact queries | Ignored activations | Duplicate collapses | Ground rule firings |
|---:|---:|---:|---:|---:|
| 1 | 34/144 | 15 | 3 | 19 |
| 2 | 56/144 | 12 | 3 | 38 |
| 4 | 100/144 | 6 | 3 | 76 |
| 8 | 144/144 | 0 | 3 | 114 |

At k=8, all three six-entity theories fit without overflow and match the independent full-capacity closure for every query. Lower-k behavior follows the preregistered FIFO insertion policy and loses exact answers as activations are ignored. These 144 queries are dependent observations from only three small theories; do not use them as a population accuracy estimate or general capacity curve.

The saved whole-run wall time is 0.064 s and peak process RSS is 12,416 KiB, Python 3.12.14, Linux 6.18.64, 5 logical CPUs (CPU model unavailable in this runtime). These tiny-run values have no matched runtime comparator, no timing threshold, and include serialization. They are not evidence of efficiency.

## Scope limits

This is a project-authored finite unary, two-premise Horn model. It does not implement temporal oscillations, the paper’s actual k-ensemble switch circuit, structured argument binding, typed-variable compression, asynchronous SPMD messages or CM-5. It does not test the paper’s O(k^m) matching structure or O(k²) network-size factors. H1/H2/H3 and historical causation remain NOT_RUN. The result verifies only the registered bank allocation, duplicate collapse, overflow and conjunction mechanics.

Raw files (`theories.json`, `query_results.jsonl`, `bank_events.jsonl`, `summary.json`, `environment.json`) are immutable. `sha256sum -c SHA256SUMS` passes from this directory.
