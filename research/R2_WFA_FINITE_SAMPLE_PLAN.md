# R2 finite-sample spectral WFA estimation

Status: **registered before sequence generation and scoring; NOT_RUN** (2026-12-04). This is a controlled estimator-recovery experiment, not an NLP or architecture-efficiency comparison.

## H/T/D/C/U

- **H:** For samples from the registered two-state stochastic WFA, rank-2 spectral reconstruction using empirical whole-string probabilities and the fixed basis `P=S={ε,a,b}` converges toward the known source distribution as the sample count increases from 100 to 10,000.
- **T:** Generate independent pseudorandom sample streams for seeds `[17,23,29,31,37]`, with each stream length 10,000. Smaller sample sizes `[100,500,2000]` use prefixes of the same stream within each seed (paired/nested design). Sample strings by starting state `π=[0.6,0.4]`, following the symbol/next-state transition weights below, and stopping with the registered state-specific stop probability. Estimate `f(x)` by full-string frequency `count(x)/N`; do not use substring occurrence counts. Form empirical `H[p,s]=f(ps)`, `hS[s]=f(s)`, `hP[p]=f(p)`, and `Hσ[p,s]=f(pσs)` over the fixed basis. Apply the same rank-2 truncated-SVD formulas as the exact reconstruction fixture. Score the recovered WFA on every string over `{a,b}` of lengths 0–8 against the exact source probabilities.
- **Source WFA:** Initial state weights `π=[0.6,0.4]`; `A_a=[[0.28,0.04],[0.02,0.25]]`; `A_b=[[0.12,0.02],[0.08,0.15]]`; stop vector `β=[0.54,0.50]`. For each state, the outgoing symbol/next-state mass plus stop mass sums to one; `f(x)=πᵀ A_x β` is a normalized distribution over all finite strings. The theoretical maximum continuation probability per step is 0.50.
- **D:** For each fit, calculate normalized finite-support L1 error `Σ_{|x|≤8}|f̂(x)-f(x)| / Σ_{|x|≤8}f(x)`, negative-score fraction, total predicted mass over the support, numerical Hankel rank, condition/singular values, and finite-value checks. **PASS** only if the exact analytic basis has rank 2; all fits are finite; mean L1 error is non-increasing at each registered sample size; and the mean paired reduction from N=100 to N=10,000 is at least 25% with a 10,000-replicate paired bootstrap 95% CI lower bound above zero (resample five seeds; bootstrap seed `314159`). **FAIL** if the CI upper bound is at or below zero or any larger-N mean error is worse than the N=100 mean. Otherwise **UNCERTAIN**. If analytic basis rank is not 2, report **NOT_RUN / invalid basis**; do not change the basis after seeing sample outcomes.
- **C:** The generator, source WFA, rank, and basis are known by construction. This favorable setup removes model selection and basis-selection difficulty. It does not establish behavior on naturally occurring language, unknown rank, noisy labels, or nonstationary input.
- **U:** One two-state source, one fixed basis, five paired sampling seeds, and support through length 8. No H1 representation comparison, H2 teacher/student deployment, H3 baseline, NLP performance, or historical-causation claim is tested. Runtime/memory are descriptive only and cannot support a speed advantage without a matched baseline.

## Reproducibility and measurement

Commit the estimator and development checks before generating the streams. Then save every generated training sequence, per-fit model parameters, all 511 source/reconstructed scores per fit, timing/resource metadata, sample seeds, package versions, and SHA-256 hashes to a new immutable result directory. Limit BLAS to one thread. Record CPU model, exposed cores, peak RSS, WFA parameter bytes, sample-generation time, and estimation time. The fit should fail closed on non-finite values and must never overwrite an existing output directory.

## Source

Balle, Carreras, Luque, and Quattoni (2014), [“Spectral learning of weighted automata”](https://doi.org/10.1007/s10994-013-5416-x), §2: spectral reconstruction from Hankel blocks of string probabilities/expectations. The reconstruction formulas were checked separately in [R2_WFA_SPECTRAL_RECONSTRUCTION_PLAN.md](R2_WFA_SPECTRAL_RECONSTRUCTION_PLAN.md). This experiment deliberately does not claim that a positive result resolves basis selection or finite-sample WFA learning in general.

## Run

After implementation is committed, run `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python experiments/wfa_minimal/finite_sample.py --out results/wfa_finite_sample_20261204`.
