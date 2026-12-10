# R2 finite-sample spectral WFA estimation

**Registered decision: PASS for this controlled estimation task.** The result does not demonstrate language-model quality or architecture efficiency.

## Hypothesis and protocol

- **H:** For samples from a known two-state stochastic WFA, rank-2 spectral reconstruction with fixed basis `P=S={ε,a,b}` converges toward the source function as the training sample grows from 100 to 10,000 strings.
- **T:** Generate independent nested sample streams for five seeds `[17,23,29,31,37]`; evaluate sample sizes `[100,500,2000,10000]`. Estimate full-string probabilities by empirical frequencies, form the registered Hankel blocks, and score all 511 strings of lengths 0–8 against the exact source WFA.
- **D:** PASS required an analytic rank-2 basis, finite fits, non-increasing mean error over the four sample sizes, at least 25% paired mean error reduction from N=100 to N=10,000, and a paired seed-bootstrap 95% CI lower bound above zero.
- **C/U:** The source WFA, state count and complete basis are known by construction; the experiment is synthetic, single-source and uses only five seeds. It does not test basis selection, unknown rank, language, H1/H2/H3 or historical causation.

## Result

All registered PASS criteria were met. Mean support-normalized L1 error decreased monotonically across sample sizes:

| Training strings | Mean normalized L1 error |
|---:|---:|
| 100 | 0.2269 |
| 500 | 0.1714 |
| 2,000 | 0.0960 |
| 10,000 | 0.0290 |

The paired mean error reduction from 100 to 10,000 samples was 0.1979 (relative reduction **87.2%**); its 10,000-replicate paired bootstrap 95% CI was **[0.1288, 0.2757]**. The mean curve was monotonic, although individual seeds were not; seed 23 worsened between 100 and 500 samples, and seed 31 worsened from 2,000 to 10,000. The positive aggregate result therefore does not imply per-seed monotonic convergence.

The estimated WFA remains an unconstrained real-valued function. At N=10,000, the five fits assigned a mean **14.2%** of the 511 evaluated strings negative scores (range 0–35.6%). Their mean predicted mass over lengths 0–8 was 0.9993 versus exact source mass 0.9987, but near-correct total mass does not remove negative probabilities. The estimator also saw empirical Hankel rank 3 in all five N≥500 fits, while it truncated to the known source rank 2. Finite-sample convergence in L1 did not by itself produce a valid stochastic automaton.

## Costs and limits

The run used Python 3.12.14, NumPy 2.3.5, one BLAS thread, x86_64 AMD EPYC 9V74 with five exposed CPUs. Total sample-generation, fit, and 511-string scoring wall time was 0.436 s; peak RSS was 51,576 KiB. A rank-2 model's numeric parameters occupy 96 bytes; the archived NPZ including metadata occupies 1,366 bytes. These timings are descriptive for a tiny synthetic model and have no matched baseline. They support no efficiency claim.

This result validates a single known, well-conditioned WFA under a fixed complete basis. It does not test the hard parts identified in the literature: basis discovery, rank selection, long-range dependencies, noisy real-world distributions, or loss alignment. It is a foundation for a separate probability-validity study; do not clip or normalize the viewed outputs and present that as confirmation.

## Reproduction

The pre-data protocol is [R2_WFA_FINITE_SAMPLE_PLAN.md](../../research/R2_WFA_FINITE_SAMPLE_PLAN.md), registered at commit `721d192`. The runner is [finite_sample.py](../../experiments/wfa_minimal/finite_sample.py). Independent verification regenerated all five training streams, checked the 20 saved parameter sets, recomputed all 10,220 predictions and recomputed the paired interval:

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python experiments/wfa_minimal/finite_sample.py --out results/wfa_finite_sample_20261204/reproduction

python scripts/verify_wfa_finite_sample.py
```

All training sequences, per-fit predictions, fit metrics, model parameter files, summary, manifest, verifier output, and hashes are preserved in this directory. The seed streams and source automaton are synthetic and contain no external data.
