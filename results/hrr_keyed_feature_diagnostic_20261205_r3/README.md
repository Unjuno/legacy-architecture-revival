# R4b attempt r3: keyed-feature adequacy diagnostic

Status: **VALIDATION-ONLY EXPLORATORY DIAGNOSTIC; NOT CONFIRMATORY.** It reuses the previously viewed R4 train and validation records to determine whether an explicit keyed lookup representation can meet the MLP adequacy gate. It is not an HRR evaluation, H1 result, H2 deployment study, or H3 comparison.

## Question and result

The input feature builder takes each episode's stored facts and each query's `(subject, relation)` only, looks up the fact with that exact key, and emits a 16-coordinate one-hot vector at the stored object's index. It does not read the query answer field. On this generator this is an answer-bearing, exact keyed retrieval transformation. Logistic regression trained on that representation reaches 100% on every validation fact-count stratum, including 4,000 queries at 16 facts. The exact dictionary executor is also 100% in every stratum. The already-viewed 1,024-hidden-unit MLP scores 72.45% at 16 facts and 41.30% at 32 facts.

The result diagnoses the original sparse fact-vector MLP's difficulty: exposing the exact key match makes the mapping trivial. It does not establish a learned representation advantage because the feature transform itself executes the lookup. The linear model is also slower than the direct dictionary in the measured complete in-memory path. No test set was generated or read, and no confirmatory H3 result exists.

| Method | 16-fact validation accuracy | Full feature-build + prediction median, 19,000 queries | Parameter bytes |
|---|---:|---:|---:|
| Exact dictionary | 100.00% | 6.59 ms | n/a |
| Keyed one-hot + logistic regression | 100.00% | 17.50 ms | 2,176 |
| Existing MLP, 1,024 hidden units | 72.45% | 98.13 ms | 4,526,144 |

Times are medians of nine serial CPU repetitions, one thread, with inputs resident in memory. They exclude process startup and data loading; the keyed route includes key-match feature construction and prediction. No warm-up was used. They are descriptive and host-specific, not preregistered architecture evidence. Logistic regression fitting on the 12,000 training episodes took 0.131 s. The timing comparison only demonstrates the cost of these implementations on this workload; it is not a general hardware-normalized benchmark.

## Data and reproduction

The run read only `train.jsonl` and `validation.jsonl` from `results/hrr_assoc_memory_20261204/working/`. Their SHA-256 values are `af3db73ae1afb73cd814cfbd5ef7faa050d614f909857f783bbd03522ff9f866` and `95c097e832d42610a34a508d9dc52784d94c8431e9e2614e207c001fa7862576`. The pre-existing MLP artifact hash is `e53b4a64462c1ed238a0495ac1d9a08c941892199d55494cc792d00c8611fbd6`.

Run from the repository root:

```sh
python scripts/run_hrr_keyed_feature_diagnostic.py \
  --out results/hrr_keyed_feature_diagnostic_20261205_r3 --repeats 9
python scripts/verify_hrr_keyed_feature_diagnostic.py \
  --result results/hrr_keyed_feature_diagnostic_20261205_r3
(cd results/hrr_keyed_feature_diagnostic_20261205_r3 && sha256sum -c SHA256SUMS)
```

The independently written audit reconstructed all 19,000 gold labels and dictionary/keyed-linear/MLP predictions, confirmed train and validation feature-label identity and all-query dictionary equality, and confirmed all three timing series were retained. Audit status: **PASS**. Output checksums are in `SHA256SUMS`.

Environment: Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0, AMD EPYC 9V74 host, Linux 6.18.64, single-thread numerical libraries. Raw predictions and per-repeat times are saved in this directory. The runner SHA-256 is `f29442ba2ea14432f090e455f7acbc1758b5caf4970df9a1b96e02a9b40ebb67`; verifier SHA-256 is `5b63fd3b4595f6b283df057f595b1873688673396e70345f0208503d85efde7a`.

## Protocol history and limits

The R4b plan was explicitly exploratory and validation-only. The r2 attempt is retained separately because its timing assignment bug was discovered after execution. The correction was applied before r3; this sequence is documented rather than represented as preregistered timing confirmation. The inputs had already been used to assess the MLP and are closed to confirmatory inference. The result is restricted to a generated 16-entity/4-relation one-hop retrieval task and says nothing about text extraction, HRR's capacity, natural data, energy, or historical causes.
