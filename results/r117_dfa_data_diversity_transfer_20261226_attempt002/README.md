# R117 matched-budget DFA table diversity and downstream transfer

Status: **independent audit PASS; synthetic table-accuracy effect replicated; downstream exact-language transfer UNCERTAIN (not supported); no test rows**.

## Design and result

R117 generated 8,192 training and 512 development four-state DFAs from the frozen 56,014-structure grammar, with 24 membership observations per task. For each of three model seeds (17, 23, 41), the low condition fit 2,048 unique task tables for 320 epochs and the high condition fit 8,192 for 80 epochs. Both used 5,120 nominal minibatch updates and 655,360 target presentations. The low set is nested in the high set. A fixed DFA candidate filter/ranker was used downstream: A chooses the lexicographically first consistent candidate; C-low/C-high rank the same candidates using the MLP table predictions.

| Seed | Dev table accuracy low → high | Paired high−low 95% CI | A exact-equivalent | C-low | C-high | C-high−C-low 95% CI |
|---|---:|---:|---:|---:|---:|---:|
| 17 | 65.97% → 72.63% | +5.88 to +7.44 pp | 46.09% | 49.02% | 44.92% | −7.42 to −0.78 pp |
| 23 | 66.20% → 72.15% | +5.17 to +6.75 pp | 46.09% | 47.27% | 46.09% | −4.30 to +1.95 pp |
| 41 | 65.68% → 72.37% | +5.86 to +7.49 pp | 46.09% | 48.83% | 45.90% | −6.25 to +0.39 pp |

**Disposition:** H1/R116-style data-diversity effect is supported in this synthetic table-prediction scope: all three paired intervals are positive, gains exceed 1 pp, and fit CPU ratios are within the registered ±20% range. H06 is **UNCERTAIN**: downstream gain is not stable and high diversity is lower than low diversity in seed 17. There is no evidence here that the table-accuracy improvement transfers to exact DFA recovery. This does not establish historical failure causes or H2/H3.

## Cost and validity

Total measured process CPU was 129.39 s, wall time 129.54 s, peak RSS 366,084 KiB, CPU-only, one OpenBLAS/OpenMP thread, batch 128, Python 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0, Intel Xeon Platinum 8573C. Per-fit CPU seconds (low/high) were 20.79/19.63, 19.07/18.22, and 20.84/18.15. Per-query full route median was about 43 μs for A and 281–294 μs for C; p95 was noisy (A 661–740 μs, C 1,215–1,422 μs). Thus learned scoring added latency and showed no serving-efficiency win. Model files are about 2.77 MB each; these are artifact sizes, not total resident-memory measurements. Energy and monetary cost were not measured. No generator or external model was used.

The independent verifier rebuilt grammar, data split, candidates and paired intervals and checked predictions/model hashes: `PASS_R117_DATA_AND_OUTPUT_AUDIT`. Test rows were not generated. H1 and H06 refer only to their registered narrow hypotheses. The original attempt001 harness failed before model fitting because of a missing imported helper; it is preserved and corrected by amendment 001. Attempt002 is a separate run and was not substituted into the preregistration.

## Reproduction

From repository root:

```sh
python experiments/faustus_minimal/dfa_reconstruction/r117_dfa_data_diversity_transfer.py build-dev --out results/r117_dfa_data_diversity_transfer_20261226_attempt002/train_dev.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 R117_REGISTERED_COMMIT=2a0f461 python experiments/faustus_minimal/dfa_reconstruction/r117_dfa_data_diversity_transfer.py run-dev --data results/r117_dfa_data_diversity_transfer_20261226_attempt002/train_dev.json --out-dir results/r117_dfa_data_diversity_transfer_20261226_attempt002/run001
python scripts/verify_r117_dfa_data_diversity_transfer.py --data results/r117_dfa_data_diversity_transfer_20261226_attempt002/train_dev.json --results results/r117_dfa_data_diversity_transfer_20261226_attempt002/run001/dev_results.json --predictions results/r117_dfa_data_diversity_transfer_20261226_attempt002/run001/predictions.npz --out results/r117_dfa_data_diversity_transfer_20261226_attempt002/run001/independent_audit.json
```

The exact data, raw predictions, fitted models, full result JSON, and independent audit are archived beside this report. SHA-256 values are in `SHA256SUMS`.
