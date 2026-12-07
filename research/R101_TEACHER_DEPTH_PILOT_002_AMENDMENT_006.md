# R101 teacher depth-adequacy pilot 002 — Amendment 006

Registered 2026-12-07 before task-data generation, labels, fitting, or scoring. This supersedes only Amendment 004's graph-cluster bootstrap statistic; no task outcomes were observed.

## Correct cluster statistic

The registered estimand is exact-query accuracy within each fixed `(program, model seed, head, depth)` cell. Each graph contributes two binary query outcomes (one positive and one negative), so its cluster value is the mean of those two correctness indicators: `0`, `0.5`, or `1`. The cell estimate is the mean of the 800 cluster values. Resample 800 graph clusters with replacement and recompute that mean. Do **not** define a cluster as successful only when both queries are correct. Amendment 004's latter wording would change the estimand and is superseded here.

For an exact efficient implementation, in registered cell order draw 20,000 rows from a multinomial distribution with `n=800` and category probabilities `(p0,p05,p1)`, the observed proportions of cluster values `0`, `0.5`, and `1`. Convert each draw to `(0.5*count05 + count1)/800`; this is exactly the empirical graph-cluster bootstrap distribution for the registered query-accuracy mean. Use the same single `Generator(PCG64(101902))`, and report `numpy.quantile(draws, 0.05/90, method="linear")`. Raw per-query outcomes remain archived so an index-resampling replay can verify the aggregate implementation.

All other Amendment 004 details, including cell order, probe seeds, and 64-pair ordering, remain. The H gate remains one-sided simultaneous lower bound ≥0.99 in all 90 cells. No confirmation set or performance conclusion follows from this amendment. It authorizes no data generation by itself.
