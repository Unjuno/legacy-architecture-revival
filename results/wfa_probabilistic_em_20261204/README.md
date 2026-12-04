# Probability-constrained WFA estimation with Baum–Welch

**Registered result: PASS** for the controlled synthetic estimator criterion in [R2_PROBABILISTIC_WFA_PLAN.md](../../research/R2_PROBABILISTIC_WFA_PLAN.md). This is not an NLP, representation-learning, or architecture-efficiency result.

## Protocol and result

The plan and runner were committed in `5b5669a` before generating samples. Five new streams (seeds 61, 67, 71, 73, 79) from the known two-state source were evaluated at nested sample counts 100, 500, 2,000, and 10,000. Each 2-state stochastic WFA was initialized from the preregistered positive Gamma draws and trained for exactly 100 Baum–Welch iterations on complete strings.

Mean normalized L1 error over all 511 strings of lengths 0–8 decreased monotonically:

| Training strings | Mean normalized L1 |
|---:|---:|
| 100 | 0.1176 |
| 500 | 0.0573 |
| 2,000 | 0.0327 |
| 10,000 | 0.0106 |

Paired mean reduction from 100 to 10,000 was 0.10698 (90.96% relative); the registered five-seed bootstrap 95% CI was [0.06794, 0.14986]. All 20 models had nonnegative parameters, transition-plus-stop row sums of one, spectral radius below one, and geometric-series mass within 1e-8 of one. At N=10,000, mean mass on the length-0–8 support was about 0.9987, consistent with a small tail beyond the evaluation horizon.

## Interpretation and limits

Direct stochastic constraints avoid both the negative-score problem of the unconstrained WFA and the nonconvergence of the square-root spectral QWA in the preceding registered study. Under this correctly specified synthetic source, finite-sample L1 error is lower than the previous rank-2 unconstrained spectral fits at each shared sample size. The sampling seeds differ and the estimators differ; treat this cross-study comparison descriptively. Baum–Welch's likelihood surface is nonconvex, and this protocol uses a single deterministic initialization for each fit. It does not establish behavior on unknown or larger state counts, natural language, or other tasks.

No matched deployment benchmark was run. The state count is two and numeric parameters occupy 96 bytes; NPZ containers are 2,142 bytes including metadata. Total sample generation, fitting, and 20×511 scoring took 5.71 seconds with peak RSS 48,820 KiB on AMD EPYC 9V74, Python 3.12.14, NumPy 2.3.5, one BLAS thread. These measurements include offline fitting and are not comparable to inference speed. The result does not test H1, H2, H3, teacher transfer, or historical causation.

## Reproduction

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python experiments/wfa_minimal/probabilistic_em.py \
  --out results/wfa_probabilistic_em_20261204_reproduction
python scripts/verify_probabilistic_wfa.py
```

The independent verifier regenerates all 50,000 training strings, checks the 20 saved models for stochastic normalization and convergence, recomputes all 10,220 predictions and L1 errors, checks the EM likelihood traces, and matches the summary. The raw sequences, model parameters, predictions, metrics, traces, environment, and SHA-256 checksums are preserved. Data are synthetic only.
