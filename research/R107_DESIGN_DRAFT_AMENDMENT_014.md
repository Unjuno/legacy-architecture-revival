# R107 design draft amendment 014: density-mixture scope

Status: **pre-data analysis amendment; not preregistered; no data generated.** This records a design consequence of exact arithmetic over the already written witness schedule. It does not change a threshold after observing an outcome.

## H / T / D / C / U

- **H:** The current 50/50 sparse/dense design estimates the registered balanced-mixture workload. Pooling without stratum reporting could hide density-dependent quality or cost and cannot justify density-invariant claims.
- **T:** Enumerate the 15 independent D* witness-length slots over `{0,1,2}` and combine their exact count distribution with the 23 fixed non-D* witness facts. Compare the resulting witness/noise allocation with the fixed 160- and 640-fact graph totals.
- **D:** Across all 14,348,907 length assignments, witness facts range from 23 to 53 (mean 38; variance 10). The sparse split has 107–137 noise facts (mean 122, 76.25% of facts in expectation); dense has 587–617 (mean 602, 94.0625%). These are exact protocol arithmetic, not measured data. The existing primary estimand remains the balanced mixture. Any R107 confirmation report must include separate sparse and dense accuracy, macro-F1, per-class recall, full-path timing, throughput, and peak-memory summaries alongside the pooled primary result. A pooled pass supports only the 50/50 mixture; density-specific robustness is `NOT_ESTABLISHED` absent separately preregistered gates.
- **C:** The task may intentionally target a fixed mixture, in which case pooling is a valid estimand. Stratum differences may arise from noise density, structural opportunities, or model interaction; this arithmetic does not establish which. Sparse/dense are both part of the intended workload and neither may be omitted from reporting.
- **U:** No candidate labels or graph data were generated. Actual class prevalence, collision rates, statistical power for each stratum, and performance heterogeneity are unknown. Ten density-relevant clusters under a balanced parity allocation may yield imprecise stratum intervals; report that uncertainty rather than implying equivalence.

## Before data generation

Keep the existing pooled primary gates unchanged for now, but amend the preregistration to include the mandatory stratum reports and scope restriction above before any clean production seed schedule is assigned. If the intended scientific claim is density robustness rather than performance on a 50/50 mixture, register explicit per-density quality and cost gates and assess their precision before generating data. Do not infer density robustness from pooled metrics.

See the reproducible [arithmetic result](../results/r107_density_noise_arithmetic_20261208_r1/README.md) and [script](../scripts/report_r107_density_noise_arithmetic.py). Overall objective remains **ACTIVE / NOT COMPLETE**.
