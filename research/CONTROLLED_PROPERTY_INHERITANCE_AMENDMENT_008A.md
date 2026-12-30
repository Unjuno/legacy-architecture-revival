# Controlled property-inheritance Amendment 008A: route- and Q-cell-aware replay

Registered 2026-12-08 before registered data generation or model scoring. This is a pre-data interface correction to Amendment 008. It does not change the task, estimands, thresholds, sample sizes, model recipes, or H1/H2/H3 decision rules.

## Issue found

The first saved-answer replay implementation keyed predictions only by `(world_id, query_id)`. That cannot represent the registered paired routes (A/B, C/D, E/G) because the same query is intentionally scored for several systems. It also cannot represent H2/H3 Q cells because the first Q queries recur in multiple Q conditions. Such rows would be misclassified as duplicates or could not be audited for route-specific omission.

## Frozen result-row and expected-scope contract

Each prediction row contains `world_id`, `query_id`, `route`, `cell`, and `answer`; identity is `(world_id, route, cell, query_id)`. Route IDs follow the preregistration: A/B/F/O score all queries in each world; E/G score the registered Q subsets for each graph scale; C/D score the H2 sample of five 16-entity KBs per seed with Q={1,4,16}. H2 sample indices use the Amendment 003 SHA-256/PCG64 recipe, with Amendment 005's five-KB count. The verifier builds the expected row schedule from route IDs explicitly passed on the command line, so it detects missing, extra, or duplicate route/cell rows. Repeated query IDs across distinct routes or Q cells are valid paired records.

Answer accuracy is reported by route, cell, seed, partition, and graph scale. Any pooled accuracy across routes/cells is descriptive only and not an inferential result. The separate hierarchical bootstrap/gate adjudicator will use seed and world/KB clusters; query rows are never treated as independent bootstrap units.

## H / T / D / C / U

- **H:** Independent answer replay can preserve all registered route/Q pairings and detect omissions without collapsing overlapping queries.
- **T:** A temporary mechanics fixture checks the same query across A/B and across overlapping E/G Q cells; it also checks wrong answers, duplicate rows, omitted rows, unknown queries, and wrong worlds.
- **D:** The paired-route case passes with two independent scores for one query; the 16-entity E/G fixture produces exactly 42 route/cell/query rows for Q={1,4,16}; all malformed/coverage mutations fail and model errors remain scored as accuracy errors.
- **C:** This is a scorer-mechanics check. Correct schedule construction in production still depends on independently audited dataset manifests and the exact route list passed to the verifier.
- **U:** No model quality, H1/H2/H3 decision, confidence interval, compute efficiency, or historical-cause claim is established.

## Status

The implementation and mechanics run are archived at [`results/controlled_property_prediction_replay_mechanics_20261208_r2/`](../results/controlled_property_prediction_replay_mechanics_20261208_r2/README.md). Registered data remain gated on integrated runners, independent statistics/gate adjudication, and full source audit.
