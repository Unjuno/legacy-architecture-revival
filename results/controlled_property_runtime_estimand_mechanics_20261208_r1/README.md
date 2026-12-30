# Full-path throughput estimand mechanics, r1

Date: 2026-12-08. Status: **PASS_MECHANICS_ONLY**.

This fixture checks each registered H2 query count (1, 4, 16) and all six H3 scale/query cells (16-entity Q=1/4/16; 64-entity Q=1/16/64). It uses synthetic positive wall-time records only; these are not architecture measurements.

The paired throughput ratios use total expected answers divided by summed full-path wall time within seed, then an equal mean across seeds. H2's C path includes extraction/compile in every per-Q reuse scenario. H3 includes route setup plus query serving. An invalid-output row's elapsed time remains in the route denominator. The slow reference agrees with the vectorized seed-then-world bootstrap within 1e-14 across all 10,000 draws for every cell. The fixture also shows how omitting H2 setup changes the estimate.

No timing was measured on models, no registered data were accessed, and H1/H2/H3 remain NOT_RUN. Timer-record capture and the production independent adjudicator remain unimplemented.

Reproduce:

```bash
python -m py_compile scripts/mechanics_controlled_property_runtime_estimands.py
python scripts/mechanics_controlled_property_runtime_estimands.py
```
