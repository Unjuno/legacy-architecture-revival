# Fresh-stream square-root spectral QWA study

**Registered result: FAIL** under [R2_WFA_PROBABILITY_VALIDITY_PLAN.md](../../research/R2_WFA_PROBABILITY_VALIDITY_PLAN.md). The estimator did not produce a normalizable distribution in any of the 20 fits. No test strings received QWA probabilities, so finite-support error is undefined.

## Protocol and outcome

The plan was committed at `457fa9e` before generating the fresh streams. Five independent pseudorandom streams (seeds 41, 43, 47, 53, 59) were sampled from the known two-state source at nested sample sizes 100, 500, 2,000, and 10,000. Each fit used a fixed 3×3 prefix/suffix basis and rank 3 for the square-root empirical-frequency series. The resulting WFA was lifted by a Kronecker square, then normalized only when the sum-transition spectral radius was below 1 and the normalizer was finite and positive.

All 20 fits were nonconvergent. The spectral radius exceeded one in every case. At N=10,000 the radii were: seed 41, 1.602; seed 43, 2.295; seed 47, 77.822; seed 53, 7.245; seed 59, 2.578. At N=100, radii ranged from 2.228 to 544.340. There were **zero** convergent fits at every sample size. The pre-registered failure rule was met because at least four of five N=10,000 fits failed to converge.

The empirical square-root Hankel block had rank 3 for all fits. Rank correctness therefore did not ensure a stable or convergent realization. The lifted QWA has 9 states; the base rank-3 WFA stores 192 bytes of numeric parameters. This does not imply that a valid runtime model exists. No latency or quality comparison is possible because the fitted QWA distributions were undefined.

## Interpretation

This is a negative synthetic result for this source, fixed basis, and finite-sample spectral procedure. It agrees with the theoretical qualification in Bailly (2011): squaring ensures nonnegative scores, but an infinite-string probability distribution requires convergence. It does **not** show that QWAs generally fail, nor that positivity constraints are impossible. It also does not prove any historical failure cause.

The previous ordinary spectral WFA's L1 convergence result remains a narrow PASS, but its negative scores make it unsuitable as a probability model. The earlier square-and-normalize diagnostic remains post-hoc only. This fresh run is separate and confirmatory for the new square-root protocol; it does not upgrade the post-hoc run.

## Reproduction and validation

Run with one BLAS thread:

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python experiments/wfa_minimal/qwa_fresh_sample.py \
  --out results/wfa_qwa_fresh_sample_20261204_reproduction
python scripts/verify_wfa_qwa_fresh.py
```

The verifier independently regenerates all 50,000 sequences, checks the saved model matrices, recomputes each lifted spectral radius, confirms all 20 nonconvergence decisions, and checks that no predictions were emitted. It reports archive verification PASS; the scientific study status remains FAIL. The exact run used Python 3.12.14, NumPy 2.3.5, AMD EPYC 9V74 (5 exposed CPUs), one BLAS thread, 0.268 s total, and 44,908 KiB peak RSS. These synthetic-run costs are descriptive, not a speed comparison.

Raw sequences, all model parameters, per-fit diagnostics, summary, manifest, verifier output and SHA-256 checksums are retained here. The run contains synthetic data only.
