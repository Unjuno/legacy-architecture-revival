# R56 QUITE sentinel-aware group feasibility

**Status: PASS for an exploratory parser-development split after a documented task-specific adjustment.** The original R51 result remains FAIL under its frozen requirement that all numeric answer fields lie in [0,1]. R55's full-network replay independently found that every repeated negative value in the inspected official-train rows produces `InconsistentEvidenceError`; R56 therefore counts only those exact cases as `undefined_posterior`, separately from numeric probability cases. It does not map the sentinel to a number or overwrite R51.

R56 derives its decision from checksummed aggregate profiles R51/R52/R53/R55; it fetched no dataset payload and read no new individual labels.

| Partition | Source groups | Premise targets | QE parse targets | Undefined posterior | Answerable probability cases | premise/QE subnetwork alignment |
|---|---|---:|---:|---:|---:|---:|
| Fit | ALARM, ASIA, CHILD, INSURANCE, MUNIN | 430 | 153 | 6 | 147 | 8/8 both |
| Development validation | HAILFINDER | 125 | 62 | 2 | 60 | 3/3 both |

Both partitions exceed the frozen thresholds (fit: 150 premises/100 answerable QEs; validation: 30 premises/25 answerable QEs). Remaining numeric targets are finite and in [0,1]; the only out-of-range cases equal the R55-confirmed zero-evidence set. SACHS and WATER are excluded from this new development split. DIABETES and HEPAR2 remain reserved and unopened. The allocation is exploratory because it uses train-only aggregate feasibility information; HAILFINDER is group-disjoint from fit, and no predictive model was tuned or evaluated.

This only establishes data feasibility. It is not H1/H2/H3 evidence, prediction accuracy, an efficiency result, proof that negative sentinels are part of the official data contract, or a final benchmark. A separate protocol must predefine the text-to-ProbLog task, representation variants, classical executor, lightweight neural baselines, uncertainty intervals and full-path cost measurements before fitting/evaluation.

Environment observation: Python 3.12.14 on Linux x86_64; AMD EPYC 9V74 with 5 visible CPUs; 17 GiB RAM (~16 GiB available at observation); no NVIDIA GPU/tool; ~16 GiB free disk; PyTorch and Transformers absent. Network policy was unrestricted. No external compute/API or paid service was used.

Protocol: [`R56`](../../research/R56_QUITE_SENTINEL_AWARE_GROUP_FEASIBILITY.md). Derivation script: [`derive_quite_sentinel_aware_feasibility.py`](../../scripts/derive_quite_sentinel_aware_feasibility.py). Inputs are the archived R51, R52, R53 and R55 aggregate profiles; their SHA-256 digests are in `profile.json`.

Reproduce:

```bash
python scripts/derive_quite_sentinel_aware_feasibility.py --output results/quite_sentinel_aware_feasibility_20261205_r1/profile.json
(cd results/quite_sentinel_aware_feasibility_20261205_r1 && sha256sum -c SHA256SUMS)
```
