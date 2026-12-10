# Query-weighted hierarchical bootstrap mechanics, r1

Date: 2026-12-08. Status: **PASS_MECHANICS_ONLY**.

The deliberately unbalanced fixture has one-query and three-query worlds. It verifies per-question weighting within each seed and equal weighting across the five seeds: B's query-weighted mean is 0.75 while the equal-world diagnostic is 0.50. The paired B−A estimate is 0.50. A slow reference and a vectorized cluster implementation match on all 10,000 PCG64 bootstrap draws; the cluster unit is world and query rows are never sampled independently.

This only verifies estimator mechanics. It does not run the registered result adjudicator, evaluate models, or establish H1/H2/H3. Runtime and throughput intervals still require a frozen estimator and implementation. No registered data were accessed.

Reproduce:

```bash
python -m py_compile scripts/mechanics_controlled_property_bootstrap_estimand.py
python scripts/mechanics_controlled_property_bootstrap_estimand.py
```
