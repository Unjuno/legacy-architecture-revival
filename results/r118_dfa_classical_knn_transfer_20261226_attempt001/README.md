# R118: DFA candidate ranking, MLP versus classical kNN

Status: **independent audit PASS; primary comparison UNCERTAIN; no test rows**.

## Design

Fresh synthetic split from the frozen 56,014-DFA grammar: 8,192 training structures and 512 development structures, 24 membership observations each, sample offset 7, seed 1182026. MLP conditions were N=2,048/320 epochs and N=8,192/80 epochs, each 5,120 nominal minibatch updates and 655,360 target presentations, for seeds 17/23/41. Classical kNN used the same observed training tasks and their truth tables, R113's symmetric-difference distance on (word,label) sets, k=8, and catalog-index tie-breaking. All candidate routes used the same complete consistency filter and ranked candidates on 487 unseen words. No generator, external model, or test rows were used.

## Results

| Seed | MLP table accuracy 2,048 → 8,192 | kNN table accuracy 2,048 / 8,192 | A exact DFA | MLP high | kNN high | MLP high − kNN high, paired 95% CI |
|---|---:|---:|---:|---:|---:|---:|
| 17 | 65.93% → 72.79% | 68.95% / 69.94% | 44.53% | 46.88% | 46.29% | +0.59 pp [−2.54, +3.71] |
| 23 | 66.47% → 72.87% | 68.95% / 69.94% | 44.53% | 45.31% | 46.29% | −0.98 pp [−3.91, +1.95] |
| 41 | 66.08% → 72.98% | 68.95% / 69.94% | 44.53% | 45.12% | 46.29% | −1.17 pp [−4.30, +1.95] |

MLP table prediction increased with diversity and exceeded high-N kNN by approximately 2.85–3.04 pp, but that improvement did not carry into exact-language recovery. The registered primary disposition is **UNCERTAIN**: none of the paired exact-recovery intervals excludes zero, and the MLP point difference fails the +1 pp threshold in every seed. This is a fresh development comparison, not test confirmation, historical-cause evidence, or an H2/H3 result.

## Full-path cost

CPU-only, one BLAS/OpenMP thread, Python 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0, Intel Xeon Platinum 8573C. Total process CPU 180.9 s, wall 181.0 s, peak RSS 436,600 KiB. MLP low/high fit seconds were 16.91/17.25, 17.54/18.04, and 17.58/16.66 across seeds. Batch-one route medians: classical A 51–56 μs; MLP high 281–338 μs; kNN high 26.1–27.3 ms. p95 was stored in the raw results. Learned scoring is much cheaper than scanning all 8,192 kNN examples, but still slower than A, and its development quality advantage over kNN is unresolved. Energy and monetary cost were not measured.

The independent audit rebuilt the grammar, data split, labels, all neighbor lists and candidate routes, recomputed exact-language equivalence and paired intervals, and passed `PASS_R118_DATA_AND_OUTPUT_AUDIT` over 3,072 routed task-arm rows. A strengthened audit also checked saved model byte counts/SHA-256 and replayed all MLP development predictions within 1e-6 absolute tolerance after FP32 archival. The first strengthened attempt used an overly tight 1e-7 tolerance; its failure and measured quantization difference are preserved in `audit_attempt002.txt` and [audit amendment](../../research/R118_DFA_CLASSICAL_KNN_TRANSFER_AUDIT_AMENDMENT_001_20261226.md). Corrected independent_audit_003 passes. No test rows exist. The [post-hoc ambiguity diagnostic](../../research/R118_CANDIDATE_AMBIGUITY_POSTHOC_DIAGNOSTIC_20261226.md) shows 162/512 unique-candidate tasks and exact recovery near the uniform-candidate reference; it is descriptive and not confirmation.

## Reproduction

```sh
python experiments/faustus_minimal/dfa_reconstruction/r118_classical_knn_transfer.py build-dev --out results/r118_dfa_classical_knn_transfer_20261226_attempt001/train_dev.json
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python experiments/faustus_minimal/dfa_reconstruction/r118_classical_knn_transfer.py run-dev --data results/r118_dfa_classical_knn_transfer_20261226_attempt001/train_dev.json --out-dir results/r118_dfa_classical_knn_transfer_20261226_attempt001/run001
python scripts/verify_r118_classical_knn_transfer.py --data results/r118_dfa_classical_knn_transfer_20261226_attempt001/train_dev.json --results results/r118_dfa_classical_knn_transfer_20261226_attempt001/run001/dev_results.json --predictions results/r118_dfa_classical_knn_transfer_20261226_attempt001/run001/predictions.npz --out results/r118_dfa_classical_knn_transfer_20261226_attempt001/run001/independent_audit.json
```

All data, raw predictions, model files, timings, result JSON and the audit report are preserved here. File hashes are in `SHA256SUMS`.
