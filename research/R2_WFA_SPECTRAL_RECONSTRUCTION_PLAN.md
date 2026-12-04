# R2 exact spectral WFA reconstruction fixture

Status: **executed 2026-12-04; PASS**. Numerical rank was 2 and maximum absolute error was 3.38×10⁻¹⁴ over 127 strings. This extends the exact scoring fixture to spectral reconstruction equations; it remains a mechanics test, not an empirical learning result. The pre-implementation registration is preserved in Git history.

## H/T/D/C/U

- **H:** Given exact Hankel observations from the registered two-state WFA and complete prefix/suffix bases `P=S={ε,a,b}`, rank-2 truncated SVD and the Balle et al. reconstruction formulas recover a WFA whose weights match the original on every string over `{a,b}` of length 0–6 to absolute tolerance `1e-8`.
- **T:** Use the fixed integer WFA in `experiments/wfa_minimal/exact_mechanics.py`. Compute `H[p,s]=f(ps)`, `hS[s]=f(s)`, `hP[p]=f(p)`, and `Hσ[p,s]=f(pσs)` for all prefixes/suffixes in the registered basis. Compute the compact rank-2 SVD `H=UΣVᵀ`, set `F=UΣ`, and reconstruct `α0ᵀ=hSᵀV`, `α∞=F⁺hP`, `Aσ=F⁺HσV`. Evaluate all 127 strings with the reconstructed WFA and compare to the hand-authored source WFA.
- **D:** **PASS** if numerical Hankel rank is 2, all 127 absolute errors are ≤`1e-8`, and the empty string is included. **FAIL** otherwise. Record singular values and the maximum/mean absolute errors.
- **C:** This uses exact, noiseless moments and a known complete basis derived from a hand-authored WFA. It does not test finite-sample estimation, basis selection, robustness to singular-value truncation, or a text task.
- **U:** No natural-language performance, H1/H2/H3, memory/latency, generalization, or historical-failure claim is tested.

## Source

Balle, Carreras, Luque, and Quattoni (2014), [“Spectral learning of weighted automata”](https://doi.org/10.1007/s10994-013-5416-x), §2 and its Hankel-factorization/reconstruction derivation. The registered evaluator fixture is [R2_WFA_MECHANICS_PLAN.md](R2_WFA_MECHANICS_PLAN.md); its 127 exact source values are archived separately.

## Reproduction

After implementation is committed, run `python experiments/wfa_minimal/spectral_reconstruction.py --out results/wfa_spectral_reconstruction_20261204`. The script must write all reconstructed values, source parameters, singular values, tolerances, and hashes; it must not overwrite an existing output directory.
