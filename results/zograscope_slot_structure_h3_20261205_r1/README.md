# R27 slot-annotated structure H3 screen (r1)

Status: **H3 FAIL for this registered implementation/task condition.** The independent fold and prediction audit passes. This is not a full natural-language semantic parser, H1 result, H2 result, historical-cause finding, or rejection of WFA in general. The overall Legacy Architecture Revival goal remains active.

## Question and task boundary

This train-only screen predicts a value-stripped, schema-preserving Cypher AST skeleton from ZOGRASCOPE's `nl_bracketed` input. That column supplies gold entity linking and typed entity/property/value spans. The task therefore tests query-structure selection under oracle slots. It does not evaluate raw-NL parsing, entity linking, query execution, or graph-answer accuracy. Exact query groups are separated, but every validation target class is represented in training; this is within-inventory query-group generalization, not unseen-structure generalization.

No official compositional or length test members and no Pole graph data were read. The official train CSV was fetched from `interact-erc/ZOGRASCOPE` commit `b2f91718b1324fdf8c759131d0d7c47c0eb33373`; SHA-256 `b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d`, Git blob `f126b8ad663ca81c37547650efad99247a4288ce`. Raw examples are not included in this archive.

## Frozen comparison and decision

- **H:** A one-state-per-output weighted linear readout over fixed hashed word unigram/bigram and character 3–5-gram features is within 1 percentage point of, and at least 2× faster than, an adequately converged one-hidden-layer width-128 MLP on the same inputs and 400 AST skeleton labels.
- **T:** Three pre-frozen query-group folds (seeds 17, 23, 29), same 65,536-dimensional hashing pipeline, single-thread CPU, maximum 150 MLP epochs with registered early stopping. Complete batch-one path includes input hashing, scoring, and output-label decoding. Fresh child processes record per-row latency and process peak RSS. Exact predictions and benchmark outputs are independently cross-checked.
- **D:** H3 screen PASS required paired query-group bootstrap lower bound for WFA−MLP accuracy > −1 pp; WFA at least 2× faster end-to-end; and no larger model bytes or isolated RSS. If the MLP failed convergence or 50% macro accuracy, decision would be UNCERTAIN instead.
- **C:** The MLP can exploit nonlinear feature combinations. A 400-class dense linear coefficient table and this scikit-learn/SciPy sparse-input path may be a poor realization of a weighted automaton; the result is implementation-specific. A weighted bag-of-n-gram classifier is only WFA-compatible, not a source-faithful reproduction of a full historical WFA system.
- **U:** Oracle slots, seen output inventory, one dataset, one CPU/software backend, and input-length distribution constrain inference. No energy, pinned clock, blind benchmark, graph execution, or literal automaton compilation was measured. Historical performance causes remain unestablished.

The thresholds were not changed after evaluation.

## Results

| Seed | WFA exact micro / macro | MLP exact micro / macro | WFA−MLP macro | WFA batch-1 p50 | MLP batch-1 p50 | WFA parameters | MLP parameters |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 17 | 84.05% / 83.88% | 85.61% / 85.35% | −1.56 pp | 133.72 ms | 0.812 ms | 232,787,424 B | 67,568,096 B |
| 23 | 83.66% / 83.79% | 85.55% / 85.88% | −1.88 pp | 124.32 ms | 0.766 ms | 232,787,424 B | 67,568,096 B |
| 29 | 83.40% / 83.42% | 84.65% / 85.32% | −1.24 pp | 137.76 ms | 0.777 ms | 232,787,424 B | 67,568,096 B |

All three MLP fits converged (41–63 epochs) and exceeded the registered 50% macro-accuracy adequacy floor. Across 2,878 paired validation records, the query-group-stratified paired bootstrap gives mean WFA−MLP exact-accuracy difference −1.56 pp, 95% CI [−3.03, −0.10] pp. All per-seed point estimates favor the MLP; per-seed intervals are wider and include zero. The registered noninferiority gate fails because the pooled lower bound is below −1 pp.

The full path is substantially slower for the linear classifier: per-seed median query-group latency ratios (WFA/MLP) are about 166×, 163×, and 178×, respectively. The corrected bootstrap expresses the intended direction as **WFA speedup versus MLP** (MLP latency / WFA latency): pooled point estimate 0.005945× (95% CI 0.005916–0.005992), far below the required 2×. The speed gate fails. The dense WFA coefficient table is also 3.44× the MLP's inference parameter bytes. Fresh-process peak RSS ties within each fold (about 840–1,062 MiB); these process peaks include Python/scientific-library imports and loading the full train CSV, so they do not resolve model-only memory.

### Audit corrections

The first audit output is preserved as `independent_audit_pre_correction.json`. It used WFA/MLP latency ratios but named the quantity “speedup” and checked the wrong direction; this verifier defect did not change the frozen threshold or the final outcome. `independent_audit_latency_estimator_correction.json` preserves an intermediate audit with a bootstrap statistic that did not exactly match its point estimator. `independent_audit_direction_fixed.json` preserves the corrected speed direction but a pooled point estimate that did not exactly match the pooled bootstrap estimator. The authoritative `independent_audit.json` fixes both: it uses query-group median MLP/WFA ratios, a bootstrap over the same group-level statistic and a pooled point estimate over the same 1,200 seed/query-group ratios. The final verifier source is `scripts/verify_r27_slot_structure_screen.py` (SHA-256 `56a46a020b380e92050f853c9649d813b18db1a5c62299b2350ec48f58466c92`). The corrected speed result fails decisively. The quality result and independent prediction/fold audit are unchanged. Do not cite the intermediate audit files as authoritative.

A capacity caveat also applies: `serialized_bytes_including_label_table` is the joblib dump of the full fitted scikit-learn estimator. For `MLPClassifier`, this retains Adam training moments in addition to inference parameters, so its artifact size is not a clean deployed-model size. The parameter-byte comparison is the valid lower-bound model-state comparison here, and it still disfavors WFA. A future deployment-size study must strip optimizer state before serialization for all trainable neural baselines.

## Independent audit

`PASS_INDEPENDENT_SLOT_SCREEN_AUDIT`: all three folds cover all 2,905 rows, have zero query-group overlap, zero exact bracketed-input overlap, zero unsupported validation labels, and partition completely. All 5,756 saved prediction records (2,878 per method) agree with fresh-process predictions and independently parsed AST targets; zero mismatches. The audited source/fold hashes match the frozen inputs.

The audit used 10,000 query-group bootstrap resamples per fold plus a stratified pooled bootstrap, seed `20261206`. Raw per-row predictions and latency records contain row IDs, class IDs/hashes, and timings only; source text is excluded.

## Reproduction

From repository root, with the pinned source CSV at `/tmp/r27src/zograscope_train_v1.csv`:

```bash
python experiments/r27_zograscope/slot_structure_screen.py \
  --input /tmp/r27src/zograscope_train_v1.csv \
  --folds results/zograscope_slot_structure_folds_20261205_r2/folds.json \
  --out results/zograscope_slot_structure_h3_20261205_r1 \
  --registered-commit 354153d0266d3be457791abb6fee65cb6b5b5e64
python scripts/verify_r27_slot_structure_screen.py \
  --input /tmp/r27src/zograscope_train_v1.csv \
  --folds results/zograscope_slot_structure_folds_20261205_r2/folds.json \
  --run results/zograscope_slot_structure_h3_20261205_r1 \
  --audit results/zograscope_slot_structure_h3_20261205_r1/independent_audit.json
```

Runner code was frozen at commit `354153d0266d3be457791abb6fee65cb6b5b5e64`. It used Python 3.12.14, scikit-learn 1.8.0, SciPy 1.17.0, NumPy 2.3.5, Linux x86_64, AMD EPYC 9V74, CPU backend, one thread. No energy measurement or clock pinning was available. Per-method timing was run in fresh Python child processes with batch size 1; the validation sweep includes 30 warmup calls then all 955–964 rows. Offline fit time is separately in `run_manifest.json`; WFA fit took 4.57–5.02 s and MLP fit 71.09–112.17 s. Those are training costs, not included in inference latency.

## Interpretation and next work

- **H1: NOT_RUN.** No modern learned representation was compared while fixing this execution mechanism.
- **H2: NOT_RUN.** No teacher-to-classical transfer or competent teacher comparison occurred.
- **H3: FAIL for this narrow implementation/task screen.** The WFA-compatible linear classifier misses both registered quality noninferiority and speed requirements against an adequate small neural baseline. It also carries more inference parameters. This does not prove an inherent limit of WFA, FAUSTUS, marker passing, or classical mechanisms.
- **Historical failure cause: UNESTABLISHED.** This experiment cannot tell whether historical systems failed because of knowledge/representation bottlenecks or execution limits.

Do not tune on these folds and claim confirmation. Next, prioritize a genuinely distinct classical execution mechanism on its native structure-aware task, with a competent CPU lightweight baseline, frozen implementation and deployment-only model bytes. Separately plan H1/H2 on a fresh licensed task; keep their status independent. Preserve official ZOGRASCOPE test and graph boundaries.
