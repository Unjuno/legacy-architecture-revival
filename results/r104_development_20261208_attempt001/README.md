# R104 development screen, attempt 001

Date: 2026-12-08 UTC
Status: `PASS_INDEPENDENT_DEVELOPMENT_REPLAY; NOT_RUN_INADEQUATE_ORACLE_OR_BASELINE`

## H / T / D / C / U

- **H (H1a):** B-pair improves exact TRUE/UNKNOWN query-pair accuracy on unseen R104 lineages with the same one-step executor. This is a development screen only; confirmation is not run unless adequacy passes.
- **T:** Generate the frozen 4,800-row dev split once, independently verify every row and label, score frozen A/F/B-mean/B-pair/O paths, and independently replay every prediction, closure result, metric, confidence interval and gate.
- **D:** Data audit passed all 4,800 rows and 48 cells ×100 with unique 76,800 entities, 38,400 facts and 9,600 queries; zero fit/dev entity or template-lineage overlap. Independent score replay passed with zero discrepancies. The development readiness gate fails because B-pair mean exact-pair accuracy is 8.33% (<95%) and every seed is below 90%, despite O=100% and A below 90%. Under the registered gate confirmation remains closed.
- **C:** Synthetic finite-template task; A/F/B systems share the task contract, and all learned systems use the same executor. Teacher pretraining exposure and template naturalness are not established. One CPU/software stack; timing is descriptive.
- **U:** This does not test confirmation H1a, H2 transfer, H3 executor advantage, open-domain inference, energy, or historical causes. The result rejects this R104 dev candidate for proceeding under the frozen protocol; it is not a general rejection of role-aware representations or historical mechanisms.

## Outcome

The preregistered primary outcome is exact query-pair accuracy: both the TRUE and UNKNOWN answers in one cluster must be correct. Individual-query accuracy is secondary. Amendment 005 clarified this before dev generation and changed no thresholds.

| System | Exact pair accuracy | Individual query accuracy | Relation accuracy | Direction accuracy |
|---|---:|---:|---:|---:|
| A | 4.17% | 52.08% | 31.25% | 37.50% |
| F | 33.33% | 66.67% | 87.50% | 62.50% |
| B-mean | 12.50% | 56.25% | 93.75% | 43.75% |
| B-pair | 8.33% | 54.17% | 93.75% | 37.50% |
| O | 100% | 100% | 100% | 100% |

F, B-mean and B-pair each have identical primary point estimates for seeds 17/29/43. This does not make them one run; per-seed serialized heads and predictions remain available. Cluster-bootstrap 95% percentile intervals for exact-pair accuracy: A 3.60–4.75%, F 31.98–34.67%, B-mean 11.58–13.46%, B-pair 7.56–9.15%.

Paired bootstrap deltas (20,000 cluster resamples, PCG64 seed 20261208): B-pair−A +4.17 pp [3.17, 5.19]; B-pair−F −25.00 pp [−26.65, −23.29]; B-pair−B-mean −4.17 pp [−5.17, −3.17]; B-pair−max(A,F) −25.00 pp [−26.65, −23.29]. Thus the +3 pp development contrast versus A is positive, but the registered stronger-baseline noninferiority margin is decisively missed. This is not a confirmation H1a PASS.

H1b direction diagnostic: B-pair−B-mean −6.25 pp, 95% CI [−6.52, −5.98], `FAIL` at development. It provides no evidence of an ordered-pooling direction benefit here. No historical-cause inference follows.

## Full-path cost

The frozen runner timed the first 200 clusters per route, batch one, including fact marking, extraction/encoder, head, parsing, graph build, fixed execution and answer decode. Median latency / throughput: A 0.064 ms / 13,375 clusters/s; F 5.48–6.07 ms / 154–175 clusters/s; B-mean 98.47–102.53 ms / 9.30–9.45 clusters/s; B-pair 91.34–107.84 ms / 8.95–10.30 clusters/s. The B paths invoke the quantized MiniLM encoder at runtime and are about 15–19× slower than sparse F at these batch-one measurements. This fails to demonstrate full-path lightweight efficiency; backend/hardware-specific comparison is limited to this environment.

Scoring process: 430.28 CPU-s, 176.05 wall-s, peak RSS 1,430,512 KiB; the independent verifier completed with zero errors; its separate CPU-time total was not recorded, so only the scorer process is claimed against the CPU cap. lscpu identified AMD EPYC 9V74 80-Core Processor after the run in the same environment; affinity [0–4], scaling governor unavailable, 3 ORT intra-op threads, CPUExecutionProvider, ORT 1.32.0, NumPy 2.3.5, scikit-learn 1.8.0, tokenizers 0.23.3. Energy not measured. Offline generation, fit/head training costs are in the prior fit report; no external model call occurred.

## Exploratory error strata (post-screen)

A separate descriptive script groups frozen predictions by gold relation, mention direction, dev template lineage, schema and orientation. It reads only saved outputs; it does not select models or change any gate. For seed 17, direction accuracy by gold relation was: F `contains` 100%, `derived_from` 75%, `assigned_to` 50%, `precedes` 25%; B-mean 50%, 50%, 50%, 25%; B-pair 25%, 25%, 50%, 50%. Exact-pair answer accuracy was equal under forward and reverse graph orientation for all routes (F 33.33%, B-mean 12.50%, B-pair 8.33%). This indicates the direction/pair failure is not isolated to a single orientation; it does not identify the causal feature failure. Full breakdown: [`error_strata_exploratory_attempt002.json`](error_strata_exploratory_attempt002.json), reproducible with [`analyze_r104_development_errors.py`](../../scripts/analyze_r104_development_errors.py). The first exploratory report contained a mislabeled error counter that included correct predictions; it is retained as `error_strata_exploratory.json`, and corrected attempt 002 counts only actual mismatches.

## Integrity and preservation

- Development JSONL content SHA-256: `7b669dc4f9c1075b30fd3db4c80d1ce1582a9113b8d7fd3280998ebd9b981cb9`; committed gzip SHA-256: `f557ee47fee9fda23611cf034922ddd60dc53249e16ccf408fce5f993cd356fe`.
- Fit source digest: `0e2655196aad749a7b37d1b2c52041d848fbce6e59cdaa30caf87264da0d8a0f`.
- Manifest SHA-256: `c81ca8c77c9c59d8b5c0817521cb2cae0e2b404e4886c784ff02e03005a192a8`.
- Independent data audit: [`data_audit_replay.json`](data_audit_replay.json), zero errors.
- Independent outcome replay: [`score_replay002/independent_verification_replay.json`](score_replay002/independent_verification_replay.json), zero errors; re-computes all predictions/answers, metrics, bootstrap intervals and gate.
- Full metrics, predictions and run metadata are in `score_replay002/` (predictions are losslessly gzip-compressed). The initial auditor/scorer/verifier implementation failures are individually preserved beside their corrected replay. No row, model, threshold, or test result was silently replaced.
- Confirmation rows remain ungenerated and unopened.

Reproduce from the repo root with the pinned local assets and dependencies available:

```bash
python scripts/verify_r104_development_data.py \
  --development results/r104_development_20261208_attempt001/development.jsonl.gz \
  --fit-gzip results/r104_fit_generation_20261208_attempt002/fit.jsonl.gz \
  --report /tmp/r104-data-replay.json
python experiments/r104_role_aware_pooling/score_development.py \
  --fit results/r104_fit_generation_20261208_attempt002/fit.jsonl.gz \
  --dev results/r104_development_20261208_attempt001/development.jsonl.gz \
  --profile-dir results/r104_fit_generation_20261208_attempt002/head_fit_profile_attempt003 \
  --model-dir /tmp/r64_minilm_model \
  --runtime-deps /tmp/r104_runtime_deps \
  --tokenizer-deps /tmp/r104_tokenizer_deps \
  --output-dir /tmp/r104-score-reproduction
python scripts/verify_r104_development_score.py \
  --dev results/r104_development_20261208_attempt001/development.jsonl.gz \
  --predictions /tmp/r104-score-reproduction/predictions.jsonl \
  --metrics /tmp/r104-score-reproduction/metrics.json \
  --report /tmp/r104-score-reproduction/independent-verification.json
```

The recorded run metadata contains exact hashes and package/hardware fields. The pinned ONNX model and tokenizer are local external assets and are not committed.

## Interpretation and next action

This H1 screen did not show the expected direction-preserving benefit. B-pair's relation accuracy matches B-mean, but its direction accuracy is lower; F is strongest on the primary outcome while using a sparse lexical path. R104 should not advance to confirmation under the frozen adequacy gate. Keep the result as `NOT_RUN_INADEQUATE_ORACLE_OR_BASELINE`, not as a confirmatory H1a FAIL. Next, audit the R104 source/template/feature and held-out-lineage strata to locate the performance failure without reopening or tuning on confirmation; then prioritize a distinct FAUSTUS-style semantic reasoning task or an explicitly preregistered follow-up. H2, H3 and historical causes remain untested.
