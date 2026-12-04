# R2 exact spectral WFA reconstruction fixture

**Status: PASS for the registered exact-moment mechanics check.** This is still not a real-data learning result.

The registered two-state integer WFA was evaluated on all 127 strings of lengths 0–6. Using exact Hankel entries for the complete prefix/suffix basis `{ε,a,b}`, the rank-2 truncated SVD recovered a numerical rank of 2 and reconstructed a WFA with maximum absolute score error **3.38×10⁻¹⁴** (tolerance 1×10⁻⁸). Mean absolute error was 9.86×10⁻¹⁵. The empty-string score matched within numerical precision (1.0 vs 0.9999999999999992).

This validates the registered Hankel/SVD recovery formulas for one noiseless, complete-basis example. It does not validate finite-sample estimation, basis selection, rank selection under noisy data, stochastic normalization, language quality, H1/H2/H3, or efficiency.

Source: Balle, Carreras, Luque, and Quattoni (2014), [“Spectral learning of weighted automata”](https://doi.org/10.1007/s10994-013-5416-x), §2. The frozen protocol is [R2_WFA_SPECTRAL_RECONSTRUCTION_PLAN.md](../../research/R2_WFA_SPECTRAL_RECONSTRUCTION_PLAN.md); the runner is [spectral_reconstruction.py](../../experiments/wfa_minimal/spectral_reconstruction.py). Every sequence score, the Hankel block, singular values, recovered weights, and script hash are archived in this directory.

Reproduce from the repository root:

```bash
python experiments/wfa_minimal/spectral_reconstruction.py --out results/wfa_spectral_reconstruction_20261204/reproduction
```

The output path must not already exist. Only NumPy is required beyond Python.
