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

## Failure-to-answer attribution (post-screen, attempt 003)

This additional replay joins the immutable development rows and saved predictions by `cluster_id`, reconstructs each predicted directed edge from the saved text mention order, and applies the one registered rule with a separate direct nested-loop implementation. It records zero disagreements with every saved route answer across all 4,800 clusters and A/F/B-mean/B-pair seeds. It reads no confirmation data, fits no models, and changes no threshold. Results are descriptive and post hoc; the gold-field replacement analyses below are diagnostics, not causal interventions.

- **H:** positive TRUE-query failures on the opened development split are more consistent with direction errors than relation-label errors for encoder-backed B/F routes.
- **T:** replay saved dev/prediction pairs by cluster ID; stratify relation, direction, role, query label and pair outcome; perform gold-field replacements as an explicitly post-hoc diagnostic.
- **D:** report counts and proportions only; require zero disagreement between replayed and saved answers. No decision threshold or candidate is changed.
- **C:** direction/relation errors interact in the rule; the counterfactual gold replacements use unavailable oracle fields; synthetic template cues may differ from natural language.
- **U:** not causal, not confirmatory, no inferential intervals, and no evidence about history, natural-language quality, H2, or H3.

The primary exact-pair failures are entirely on the positive query: UNKNOWN accuracy is 100% (4,800/4,800) for every route and seed, while TRUE accuracy equals exact-pair accuracy. Thus A is 4.17% (200/4,800), F 33.33% (1,600/4,800), B-mean 12.50% (600/4,800 per seed), and B-pair 8.33% (400/4,800 per seed). All failed pairs have a wrong TRUE answer while the UNKNOWN answer is right. This is positive-derivation recall failure in this development set, not an observed false-positive problem.

Across every fact role (primary, alternate, and background), B-mean predicts relation correctly 93.75% but direction correctly only 43.75%; B-pair is 93.75% relation and 37.50% direction. F is 87.50% relation and 62.50% direction. Accuracy was uniform across fact roles in this balanced synthetic split; the weakness is not isolated to primary proof edges. In a gold-field replacement diagnostic, replacing every predicted direction with its gold value raises exact-pair accuracy to B-mean 87.50%, B-pair 87.50%, and F 75.00%; replacing only relation labels raises them to 12.50%, 8.33%, and 37.50%, respectively. For A, direction replacement leaves 4.17%, while relation replacement raises it to 8.33%. These are upper-bound error-localization diagnostics using oracle labels, not deployable scores and not proof that direction alone caused the failures.

The finding sharpens—but does not change—the registered result: representation errors on edge orientation appear to be a major bottleneck for B/F, while relation prediction alone is comparatively strong; the one-step executor and answer replay are internally consistent. The data are formulaic synthetic sentences, all model routes score poorly on the positive derivation, and no natural-language validity or historical-cause conclusion follows. Confirmation remains unopened. Full grouped counts, relation confusion, per-seed query strata and counterfactual tables are in [`failure_attribution_exploratory_attempt003.json`](failure_attribution_exploratory_attempt003.json); reproduce with [`analyze_r104_failure_attribution.py`](../../scripts/analyze_r104_failure_attribution.py). Script SHA-256: `87bcbb2122beaef3cbe74c0c26793cfd8d1e130e7ba323db0d974d8aaab36db2`; report SHA-256: `d1b21d01c98fcb12613a3a71b5c570e21ccd0a5f769e6ed071c8da87117bacf3`.

## Static label/feature path audit

Static inspection found the direction target is consistently defined as whether the semantic `source` string occurs before `target` in the raw sentence: `fit_heads.py::mark_fact`, the development scoring helper, and the independent data verifier all use that offset relation. `features.py::mark_mentions_by_surface_order` substitutes `[E1]`/`[E2]` strictly by observed surface order and has no gold-role input. `ordered_pair_features` returns global mean, E1 mean, E2 mean, and ordered E1−E2; scoring later maps the predicted `source_first` field back onto the two surface-ordered entity IDs before applying the fixed rule. The attribution replay confirms zero answer discrepancies. No obvious direction-label inversion or entity-order alignment bug was found in this code path. This is static code consistency, not independent semantic validation of all authored templates or proof that the encoder has enough information to infer relation roles. The inspected source hashes are: `fit_heads.py` `b7efc70d789d9d25b832db2d51b617422c0631d2cc0138d9d3f9dbdcc643d9f9`, `features.py` `8be0aa523db10e1efb3a4a648ca893aa2c665d5de4aebc62d7cc10af06cb4679`, `score_development.py` `01bc69e4b07e524e637ce3cf20b1ae0f526adbdabd031246437fde5727b0caea`, and `verify_r104_development_data.py` `7df60a1dda9a56a6a505b537909ea428fa75b1686f7886d76636bde430b4980a`.

The registered runtime boundary remains unfavorable: B-pair includes quantized MiniLM at serving time and measured 8.95–10.30 clusters/s versus sparse F at 154–175 clusters/s on this host. The post-hoc direction diagnostic does not imply that a future correction can keep the encoder, meet the accuracy gate, or recover a speed advantage. A follow-up must use a fresh preregistered split, first verify semantic/template adequacy, compare an explicit low-cost direction-aware representation against the encoder and sparse routes, and charge the complete serving path. Do not tune R104 dev.


## Seed and template decomposition (post-screen, attempt 004)

This read-only analysis compares the committed development rows with serialized predictions from score replay 002. It did not rerun a model, fit a head, alter a threshold, or read confirmation. Across every pair among seeds 17/29/43, F, B-mean, and B-pair predictions were exactly identical on all 38,400 facts: zero relation, direction, or joint disagreements. Thus equal seed-level scores do not provide independent seed robustness here; this particular training pipeline produced identical predictions.

Every development template lineage has 2,400 occurrences. For the 16 relation/template cells in lineages 8–11, gold `source_first` exactly matched the generated entity surface order in every case: each cell has either 2,400 true or 0 true labels. This follows from formatting `a=source`, `b=target` and the authored placeholder order. Semantic source/target assignment is separately varied by the generator, so mention order alone is not a valid universal direction rule; cues in the sentence are required. The result is a property of this synthetic design and does not itself show that the natural-language wording is ambiguous or defective.

Template results show severe cellwise separation, often exactly 0% or 100%, and different patterns across routes. For example, B-mean seed 17 gets assigned_to t9/t10 and derived_from t8/t9 direction right on all 2,400 examples per cell, but gets assigned_to t8/t11 and derived_from t10/t11 wrong on all examples; the relation head is correct on these cells. B-pair has a different direction pattern, while F has additional relation errors on selected cells. This points to a template-dependent generalization failure, but the finite cell design and lack of an independently adjudicated natural-language set prevent attributing it to linguistic ambiguity, a relation-specific semantic cue, encoder representation, or template memorization.

Parser audit: all 9,600 parsed queries and 4,800 parsed rules were correct (`metrics.json`); therefore the observed misses are downstream of parsing for this dataset. The frozen prediction replay still agrees with all saved answers. H/T/D/C/U and complete counts are in [`template_direction_exploratory_attempt004.json`](template_direction_exploratory_attempt004.json). Input hashes: development gzip `f557ee47fee9fda23611cf034922ddd60dc53249e16ccf408fce5f993cd356fe`; predictions gzip SHA-256 recorded in the report. The next useful experiment is a newly preregistered, independently authored and semantically reviewed template set, with split/lineage separation and seed artifacts checked for actual prediction diversity, before changing the representation or opening confirmation. The current development split remains closed to tuning.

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

This H1 screen did not show the expected direction-preserving benefit. B-pair's relation accuracy matches B-mean, but its direction accuracy is lower; F is strongest on the primary outcome while using a sparse lexical path. The new development-only attribution identifies direction as a plausible major learned-representation bottleneck for B/F but does not establish causality. R104 must not advance to confirmation under the frozen adequacy gate; retain `NOT_RUN_INADEQUATE_ORACLE_OR_BASELINE`, not a confirmatory H1a FAIL. Do not tune on this opened dev split. Any follow-up requires a fresh preregistered split and source review; H2, H3 and historical causes remain untested.

## Seed mechanism correction (post-screen, attempt 005)

A follow-up source-and-artifact audit clarifies the exact seed identity reported in attempt 004. `fit_heads.py` reuses the same fit examples, feature matrices, and labels for seeds 17/29/43, and passes each value as `random_state` to `LogisticRegression(solver="lbfgs")`. The installed scikit-learn 1.8.0 API documents `random_state` as used by `sag`, `saga`, and `liblinear` to shuffle data, not by `lbfgs`; the LBFGS implementation starts from zero coefficients. Across all nine seed pairs, each of F, B-mean, and B-pair, and both relation/direction heads, saved coefficient arrays, intercepts, classes, and iteration counts are exactly equal. Thus seed equality is expected for this deterministic estimator configuration, not evidence of an accidental collapse or three independent stochastic replications.

The descriptive R104 metrics and development-gate failure are unchanged. Its cluster-bootstrap intervals describe uncertainty over sampled clusters conditional on one deterministic fitted estimator; they do not estimate training-seed variability. Future multi-seed claims must use a training procedure with a registered stochastic degree of freedom that actually depends on the seed (or explicitly treat this estimator as one deterministic learner and omit seed replication). This finding does not explain the low direction accuracy, establish a causal representation defect, or rescue R104's inadequate 8.33% B-pair exact-pair result. The analysis reads frozen fit artifacts and software/source metadata only; it does not read development or confirmation rows, refit, or alter thresholds. Full comparisons and environment/source hashes: [`seed_determinism_exploratory_attempt005.json`](seed_determinism_exploratory_attempt005.json); reproduce with [`audit_r104_seed_determinism.py`](../../scripts/audit_r104_seed_determinism.py).
