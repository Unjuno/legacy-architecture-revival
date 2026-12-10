# Paired hierarchical statistics core mechanics, r1

Date: 2026-12-08. Status: **PASS_MECHANICS_ONLY**.

Added `experiments/controlled_property_inheritance/statistics.py`, a pure numerical core for query-weighted ratio estimators and the frozen seed-then-world paired bootstrap. It expects already paired per-world/per-KB numerator and denominator arrays; it does not read, validate, or adjudicate predictions, timing logs, dataset manifests, or gates.

The synthetic test has five seeds, three world clusters per seed, and two paired endpoints (query-weighted accuracy difference and a positive speed ratio). The vectorized core matches a scalar reference on all 10,000 draws exactly for the fixed chunking/PCG64 schedule. A zero denominator is rejected. During source review, a draft point-estimate helper that accidentally averaged across endpoint columns was caught and fixed before commit; the final output preserves one distinct mean per endpoint. No registered rows or model results were used.

This is a statistics primitive, not the independent adjudicator or integrated runner. Those must bind and replay raw predictions, raw timing components, input/audit/code/environment hashes, completeness and gates before any registered data access.

Reproduce:

```bash
python -m py_compile experiments/controlled_property_inheritance/statistics.py scripts/mechanics_controlled_property_statistics_core.py
python scripts/mechanics_controlled_property_statistics_core.py
```
