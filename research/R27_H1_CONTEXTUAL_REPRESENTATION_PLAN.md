# R27 H1 contextual representation train-only screen

Status: **frozen train-only feasibility protocol; exploratory, not confirmatory**. The official train member has already been inspected in prior R27 profile work. No official validation/test CSV or graph dump is admissible.

## H/T/D/C/U

- **H:** With the same output inventory, grouped folds, linear one-vs-rest readout, decoding and AST renderer, frozen DistilBERT contextual `[CLS]` features improve exact value-stripped AST skeleton prediction over the fixed hashed word unigram/bigram representation.
- **T:** Use only the three registered R27 folds (seeds 17/23/29) and pinned source CSV. Compute DistilBERT `distilbert-base-uncased` last-layer `[CLS]` features from raw `nl`, max length 128, eval/no dropout, fp32 CPU. No fine-tuning. L2-normalize embeddings, train the same `SGDClassifier(loss='log_loss', alpha=1e-5, max_iter=1000, tol=1e-4)` per fold, and compare to the frozen lexical output from the corresponding exact fold. The pooled training/heldout embeddings are deterministic; report one model readout per seed. Bootstrap paired per-query-group correctness differences with 10,000 resamples, seed 20261205; report micro and eligible-class macro.
- **D:** H1 screen PASS only if contextual minus lexical micro exact accuracy is ≥3.0 pp and the 95% query-group-bootstrap lower bound is >0. This is train-only screen evidence; no confirmatory or historical-cause claim.
- **C:** DistilBERT pretraining may overlap benchmark text; contextual gains can reflect pretrained knowledge rather than the representation interface itself. Different feature dimension/conditioning may help the linear solver. The experiment does not establish attention-free runtime.
- **U:** The data are previously inspected, within-skeleton exact-query-group holdout, not unseen-template/general-compositional evaluation. Targets omit entity values. Tokenizer/model CPU latency is expected to be material and is part of the H1 full input path, not an H2 deployment result.

## Pinned teacher and software

- Model: `distilbert/distilbert-base-uncased`, Hub revision `12040accade4e8a0f71eabdb258fecc2e7e948be`; official Hub metadata reports Apache-2.0, public and ungated.
- Config SHA-256: `69c94b0222d5d1f4b0ad027ca7416cdafb98378cbbb8305d0bf47c9365c60c83`.
- Tokenizer config SHA-256: `a025160ef0431f1a392f6f050c1310f4c5d9fb6f275932dbccba73c4d214bf10`.
- Vocab SHA-256: `07eced375cec144d27c900241f3e339478dec958f92fddbc551f295c992038a3`.
- Tokenizer JSON SHA-256: `ce64fce797c24f68df90b40a3f74f579b336a493db14bd583fd520ea0d8c9a98`.
- Safetensors SHA-256: `5e3f1108e3cb34ee048634875d8482665b65ac713291a7e32396fb18f6ff0063`, 267,954,768 bytes.
- Software environment to record exactly at run: Python, torch, transformers, tokenizers, NumPy, SciPy and scikit-learn versions; CPU thread count 1; CPU model; cache/local-only status. Use `local_files_only=True`; do not allow implicit network model updates.

## Execution and archive requirements

1. Verify every artifact hash at the local checkpoint before model load and record model file hashes.
2. Rebuild folds using frozen runner; independent verifier must confirm exact query/NL group non-overlap and support.
3. Cache embeddings only within the temporary run; archive no raw text or dense embeddings. Save row ID, fold, predicted class ID and skeleton hashes only.
4. Measure tokenizer+DistilBERT full input encoding separately from linear readout, using three warmups and 30 timed single-row calls plus batched dataset throughput. Report cold load separately. Capture isolated fresh-process max RSS with method-specific child processes. Report exact device, dtype, backend, batch size and threads.
5. Record offline extraction time, CPU hours, checkpoint bytes and readout fit time separately. No energy number unless measured.
6. Independent verifier recomputes fold-label hashes, prediction record integrity, all exact accuracies and 10,000 paired group-bootstrap samples from saved sufficient statistics.
7. Keep official test files closed. H2 requires a separate encoder-free compiled student experiment. H3 requires an adequately trained same-input comparator and complete-path resource gate.
