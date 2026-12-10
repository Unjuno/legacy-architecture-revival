# R70 lifecycle amortization diagnostic (post hoc)

Date: 2026-12-06  
Status: **DESCRIPTIVE LOWER BOUND ONLY**. This analysis uses archived R70 training and timing summaries. It does not reload models, inspect prediction rows, regenerate examples, rescore confirmation data, or change the registered H2/H3 decisions.

## Question and calculation

R70's registered serving comparison excludes offline model fitting and table compilation. This diagnostic estimates how many repeated R70 graph-cluster requests would be required to recover the extra offline cost of constructing the compiled marker route compared with directly fitting the MLP used for H3.

For each paired program seed, model seed, and query density, the calculation is:

```text
ceil(max(0, R-GCN fit - MLP fit + marker load - MLP load)
     / (MLP complete-path p50 - marker complete-path p50))
```

The saved R-GCN per-seed `fit_seconds`, MLP per-seed `fit_seconds`, route load times, and per-graph-cluster p50 timings are used. Each request is one graph-cluster workload containing Q queries. The script also reports the equivalent number of individual query answers by multiplying the cluster-request count by Q.

R70 did **not** record rule-extraction wall time. The calculation sets this missing cost to zero, so all counts are optimistic lower bounds. They are not estimates of the actual break-even point. The analysis charges the fitted teacher to marker creation and compares it with direct MLP fitting; this is one lifecycle accounting scenario, not the registered serving-only H3 gate. Data generation and other shared costs are excluded. No confidence intervals are reported because this was a post-hoc arithmetic diagnostic, not a preregistered inferential analysis.

## Result

| Queries per graph cluster (Q) | Optimistic break-even cluster requests across 9 paired cells | Median equivalent individual query answers |
|---:|---:|---:|
| 128 | 169,600–435,684; median 245,944 | 31,480,832 |
| 256 | 83,767–216,413; median 122,664 | 31,401,984 |

Across the nine cells, teacher fit took 138.9–353.0 seconds per seed, compared with 17.2–41.0 seconds for MLP fit. The measured serving saving was 0.703–0.745 ms per graph-cluster request at Q=128 and 1.412–1.445 ms at Q=256. The serving advantage therefore remains real under the registered test, while amortizing teacher fitting against direct MLP fitting would require tens of millions of query-answer operations even under the zero-extraction-cost assumption.

For H2, teacher fitting is common to both the fitted-teacher and compiled-marker routes, so it cancels in the marginal lifecycle comparison. The incremental table-extraction cost is not recorded; **H2 lifecycle break-even is not estimable from this archive**.

## Limits and reproduction

- These are single-host CPU timing summaries and point calculations, with no uncertainty interval for lifecycle crossover.
- Training measurements cover the saved per-seed fit procedure; they do not represent energy or cross-backend performance.
- The comparison is limited to already structured synthetic one-step relation-composition workloads.
- Do not interpret the break-even lower bound as a deployment promise. The unknown extraction cost raises it, and real text-to-graph acquisition remains outside R70.

Reproduce without loading models or touching prediction files:

```sh
python scripts/analyze_r70_lifecycle_amortization.py \
  --archive results/r70_new_program_20261206_r1 \
  --output results/r70_lifecycle_amortization_YYYYMMDD_rN/summary.json
```

The immutable machine-readable output is [`summary.json`](summary.json); it records SHA-256 hashes for every metric/training input and for the analysis script. The script refuses to overwrite an existing output. R70's serving PASS remains unchanged.
