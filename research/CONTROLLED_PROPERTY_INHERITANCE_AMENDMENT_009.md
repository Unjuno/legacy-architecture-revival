# Controlled property-inheritance Amendment 009: query-weighted hierarchical estimands

Registered 2026-12-08 before registered data generation, model fitting, scoring, or access. It clarifies the primary accuracy estimator and paired hierarchical bootstrap; it does not change the task, data, quality thresholds, comparison routes, or H1/H2/H3 separation.

## Issue

The preregistration says the primary metric is exact answer accuracy per question, but does not explicitly define whether the two graph scales or worlds receive equal weight in a pooled analysis. The data-free bootstrap profile used the mean of per-cluster values, which would give each world equal weight; because worlds contain 16 or 64 questions, that differs from query-weighted accuracy. No registered outcomes have been observed, so this ambiguity is resolved before data access.

## Frozen point estimator

For each seed and each registered route/cell, accuracy is `sum(correct query rows) / sum(expected query rows)` over the relevant worlds. This is question-weighted within seed. The across-seed point estimate is the arithmetic mean of the five seed-specific accuracies, so each independent seed has equal weight. For paired comparisons, compute each seed's difference from the query-weighted route accuracies using the same included worlds and query IDs, then average the five seed differences. H1 overall and stratum estimates follow the same rule within their predeclared rows. H2 and H3 are reported separately for each Q or scale/Q cell; cells are never pooled for a gate.

## Frozen hierarchical paired bootstrap

Use the 10,000-replicate NumPy PCG64 bootstrap already fixed by Amendment 007. In each replicate, sample five seed indices with replacement. For every sampled seed occurrence, sample that seed's independent world clusters with replacement, retaining all query rows and all paired methods from each sampled world. Within a sampled seed occurrence, recompute accuracy from total correct rows divided by total query rows; paired route differences use the same sampled world indices and query rows. Average the resulting seed-level statistics equally over the five sampled seed occurrences. Percentile 2.5th and 97.5th quantiles form the two-sided 95% interval. For H2 the cluster is a selected KB world; for H1/H3 it is a world. Never resample query rows.

Per-seed adequacy gates use the observed seed-specific query-weighted accuracy; mean adequacy is the equal-seed mean. H2 quality and H3 accuracy intervals are computed separately for each registered Q/scale cell. Any route pair lacking identical world/query coverage is an integrity failure, not a partially paired comparison. This amendment does not freeze runtime/throughput estimators; the full-path runner protocol must specify and test those before any registered scoring.

## H / T / D / C / U

- **H:** The explicit query-weighted, equal-seed estimator and paired cluster bootstrap can be implemented reproducibly and differ from an equal-world mean on a deliberately unbalanced fixture.
- **T:** Run a data-free fixture with unequal query counts per world, five seeds, paired route outcomes and a fixed PCG64 schedule; independently compute point estimates and bootstrap quantiles with a simple reference implementation.
- **D:** Optimized and reference implementations agree on per-seed accuracy, equal-seed estimate, paired differences, and all bootstrap draws/quantiles; no query-level resampling occurs.
- **C:** This weighting reflects the preregistered “per question” metric; a world-weighted estimand could answer a different question, but cannot replace it post hoc.
- **U:** No model or architecture outcome follows. Runtime/throughput CIs, integrated execution, and all registered H1/H2/H3 results remain NOT_RUN.

## Status

This amendment is a pre-data analysis freeze. The mechanics reference and production independent statistical adjudicator remain to be implemented and source-audited before registered data are generated.
