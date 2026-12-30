# R27 slot-annotated contextual representation H1 screen

Status: **frozen train-only exploratory follow-up; H1 FAIL for this CLS candidate, independent audit PASS**. The output labels and this validation split had already been viewed in R27 H3. This is not a blind confirmation and must not be described as such.

## Scope and inherited condition

Use the distinct oracle-conditioned `nl_bracketed` → value-stripped AST-skeleton task in [the parent R27 plan](R27_SLOT_ANNOTATED_STRUCTURE_PLAN.md). The input supplies exact entity/property/value slots, so this does not test raw-NL entity linking or full semantic parsing. Use only the pinned 2,905-row official training CSV and the exact three frozen query-group folds in `results/zograscope_slot_structure_folds_20261205_r2/folds.json`. Official evaluation members and the Pole graph remain closed.

## H/T/D/C/U

- **H:** Keeping the output inventory, train/validation rows, linear log-loss readout, fit hyperparameters, decoder, and AST-skeleton target fixed, frozen contextual `[CLS]` features improve exact skeleton accuracy over the lexical feature representation.
- **T:** On each frozen seed (17/23/29), compute last-layer DistilBERT `[CLS]` from `nl_bracketed`, max length 128, eval mode, fp32 CPU. L2-normalize each 768-D vector. Train `SGDClassifier(loss='log_loss', alpha=1e-5, max_iter=1000, tol=1e-4, random_state=seed)` on the same train IDs. The lexical A predictions are the archived R27 H3 `wfa_linear` predictions, whose same feature/readout/folds are already fixed and independently audited. Check all row IDs, gold label hashes and fold hashes before comparing. Report micro/macro exact accuracy and paired exact correctness by exact raw `mr` query group. Use 10,000 per-seed query-group bootstrap draws with RNG seed `20261205`.
- **D:** H1 screen PASS only if mean contextual-minus-lexical micro exact accuracy is at least +3.0 percentage points and the paired query-group 95% CI lower bound is above zero for every seed. Otherwise FAIL for this frozen CLS candidate. Thresholds are inherited from the preregistered R27 H1 protocol and cannot be changed after output scoring.
- **C:** DistilBERT pretraining may have seen related language and its `[CLS]` geometry may not encode compositional query structure. A 768-D feature plus this linear optimizer differs in dimensionality and conditioning from the 65,536-D lexical vector; the tested representation includes that interface. Gold slots dominate part of the task.
- **U:** The validation examples were already used in R27 H3 and prior train-only profiling, so all results are exploratory. This is within-inventory query-group prediction, not unseen AST composition. Transformer tokenization/encoding is included in input-path cost and requires a large runtime model; H1 is not H2. No graph accuracy, energy or historical failure cause is measured.

## Pinned model and runtime measurements

Use `distilbert/distilbert-base-uncased` revision `12040accade4e8a0f71eabdb258fecc2e7e948be`; verify all files against hashes in `R27_H1_CONTEXTUAL_REPRESENTATION_PLAN.md`, load locally only, and record Python/torch/transformers/tokenizers/NumPy/scikit-learn versions, CPU, threads, dtype and checkpoint bytes. Extract embeddings once per source row in batches of 32, recording train and validation extraction time separately. Cache features only in memory and do not archive embeddings or raw NL/query text. Record contextual readout fit time per seed. For full-path context, time 30 single-row calls per seed with three warmups; each timed call includes tokenization, encoder, L2 normalization, prediction and label decode. Record per-call latency, p50/p95/p99 and model-load/extraction cost separately. Energy and method-isolated RSS are `NOT_MEASURED` unless a valid isolated measurement is available.

## Independent audit and archive

Implement a separate verifier that reads the pinned train CSV, frozen folds and prior H3 prediction records; recomputes target AST hashes, train/validation partitions, exact query/input overlap, row/gold-label alignment, accuracy, macro accuracy and the registered paired query-group bootstrap. Require exact coverage and zero mismatch. Store row IDs, predicted class IDs, correctness, SHA-256 hashes and timing records only. Archive all run outputs and `SHA256SUMS`; preserve failures. The H3 result remains a separate H3 FAIL and is not altered by H1.

## Interpretation boundary

H1 concerns representation under a fixed light readout. It does not imply H2 transfer or H3 superiority. Since this validation split was used by H3, even a PASS remains exploratory. Continue with a fresh preregistered task for confirmation. Keep the overall research goal ACTIVE.


## Outcome (appended after the frozen protocol)

The independent audit passes, but the frozen H1 candidate fails decisively. Mean contextual-minus-lexical micro accuracy is −51.67 pp; seed-specific paired query-group 95% CIs are all below zero (−57.63 to −48.76 pp; −57.63 to −48.31 pp; −53.37 to −44.55 pp). The 268 MB DistilBERT checkpoint adds 154.89 s of offline extraction across the 2,905 source rows; measured single-row contextual input-path p50 is 48.58–50.89 ms. This fails H1 for fixed CLS features only; it is not an H2 result because serving still requires an attention-based transformer. See the [full report](../results/zograscope_slot_contextual_h1_20261205_r1/README.md). H3 remains a separate FAIL for the WFA-compatible linear mechanism versus MLP. The viewed folds are closed to tuning-as-confirmation.
