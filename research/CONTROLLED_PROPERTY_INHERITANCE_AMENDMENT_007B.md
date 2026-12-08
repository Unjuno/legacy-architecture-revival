# Amendment 007 execution addendum: partition-specific bootstrap workload and conservative load reserve

Registered 2026-12-08 before attempt005 and before registered data generation, model fitting, label access, or task scoring. This addendum corrects the resource profile granularity and includes a conservative model-load reserve. It does not change the H1/H2/H3 estimands, thresholds, seed/world counts, or inferential method.

## Attempt004 audit finding

Attempt004 ran the H1/H3 bootstrap on 700 pooled synthetic clusters and H2 on five synthetic KB clusters, each once. The frozen analysis contract requires separate partition-level analyses: development and confirmation are distinct outcomes. It also needs to profile all registered paired endpoints together in each resampling pass: H1 one endpoint; H3 six scale/Q endpoints; H2 three Q endpoints. Attempt004's raw report remains immutable and is a partial profile, not the final statistical-path budget result.

## H / T / D / C / U

- **H:** Partition-specific bootstrap for all registered endpoints plus the conservative model-load reserve still fits the study budget.
- **T:** Preserve attempt004's runtime paths. In attempt005 run four hierarchical paired-bootstrap profiles, each with 10,000 replicates and vectorized endpoint summaries: H1/H3 development (200 worlds/seed, seven endpoints), H1/H3 confirmation (500 worlds/seed, seven endpoints), H2 development (5 KBs/seed, three Q endpoints), H2 confirmation (5 KBs/seed, three Q endpoints). Resample seeds first, then world/KB clusters within sampled seeds; never resample individual queries. Compute 2.5th/97.5th percentile bounds for each endpoint. Use deterministic PCG64 seeds 910007–910010. Also include a conservative one-time 27.882628 process-CPU-second reserve equal to the entire prior pinned-model load/forward preflight, even though this overcounts some overlapping forward work.
- **D:** The profile only passes if all four partition-specific bootstrap workloads finish with the fixed replicate/endpoint counts, the measured projected five-seed paths plus prior components and conservative preflight reserve remain ≤21,600 process-CPU-seconds after 1.5× margin, and peak RSS <12 GiB. Any missing partition/path is `UNCERTAIN`; overrun is `NOT_RUN_BUDGET_EXCEEDED`.
- **C:** Synthetic outcomes profile resampling cost only. Cluster counts and grouping match the registered design; actual score values and confidence bounds are not evaluated. The full preflight CPU reserve is intentionally conservative and not a measured per-load cost.
- **U:** No task metrics, H1/H2/H3 evidence, teacher adequacy, or historical failure cause.

Attempt005 output path: `results/controlled_property_inheritance_remaining_paths_profile_20261208_attempt005/profile.json`. Attempts001–004 remain append-only; the attempt004 interpretation note records this grouping correction.
