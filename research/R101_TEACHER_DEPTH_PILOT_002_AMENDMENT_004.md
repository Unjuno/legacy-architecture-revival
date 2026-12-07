# R101 teacher depth-adequacy pilot 002 — Amendment 004

Registered 2026-12-07 before task-data generation or model fitting. This freezes the remaining deterministic score/replay details; no task outcomes were observed.

## Probe RNG and bootstrap implementation

For the exact-table probe graph for program seed `p` and ordered relation pair `(a,b)`, use `PCG64(700000 + 1000*p + 8*a + b)`. The same 64 probe graphs per program are scored by all three initialization seeds; they are generated in lexicographic `(a,b)` order. The four query heads are evaluated in ascending D0–D3 order.

Development cell order for scoring and replay is program seed 404/505/606, model initialization seed 52001/52003/52007, then `(head,depth)` in the preregistered order. Within a cell, graph order is increasing graph index. The original cluster-statistic sentence in this amendment is superseded by Amendment 006, which preserves the preregistered mean of the two query outcomes. The simultaneous one-sided lower endpoint is `numpy.quantile(draws, 0.05/90, method="linear")`. Store observed cell rates and lower endpoints; replay must reproduce them from raw logits and labels.

## Claim boundary

These are deterministic implementation choices under the already registered statistics and seeds, not post-result tuning. Probe/replay code and hashes remain part of the frozen source manifest. No confirmation set is authorized. H1/H2/H3 and runtime advantage remain NOT_RUN.
