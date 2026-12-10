# Post-hoc quadratic-WFA probability-validity diagnostic

**Exploratory only; not preregistered and not a confirmatory result.** This diagnostic reuses the same source WFA, seeds, sample streams, rank, basis, and viewed outputs from the finite-sample study. It does not alter the registered primary PASS.

Bailly (2011) defines a quadratic weighted automaton (QWA) by squaring a WFA series. For a fitted WFA score `q(x)`, the QWA computes `q(x)^2`, which removes negative per-string scores. The induced series can be normalized only when it converges; the source gives the normalizer through the geometric series over the Kronecker-squared transition matrices.

Applying this transform to the 20 saved rank-2 models gave:

| N | Convergent/total | Mean normalized L1 over convergent fits |
|---:|---:|---:|
| 100 | 5/5 | 0.6924 |
| 500 | 5/5 | 0.7205 |
| 2,000 | 4/5 | 0.7152 |
| 10,000 | 5/5 | 0.7131 |

All convergent fits yield nonnegative normalized probabilities. One N=2,000 fit did not converge and could not be normalized. However, the normalized QWA's finite-support L1 error remains high and does not decrease across these sample sizes. This contrasts with the signed WFA's much lower L1 error at N=10,000, which still has negative scores. These viewed runs suggest that squaring alone does not solve finite-sample probability estimation at this rank. Because this analysis is post hoc and uses the same data and source model, it is hypothesis-generating only.

The square lifts the runtime state dimension from 2 to 4. This diagnostic did not measure end-to-end latency, serialized QWA size, or a matched baseline. It gives no efficiency conclusion.

Reproduce the diagnostic into a fresh directory with `python scripts/audit_wfa_qwa_posthoc.py --out results/wfa_finite_sample_20261204/posthoc_qwa_diagnostic_reproduction`. The script reads the archived NPZ parameters and writes per-string QWA probabilities, convergence, normalizers, and finite-support errors. It does not refit or tune the models.
