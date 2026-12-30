# R27 frozen DistilBERT H1 train-only screen r1

Status: **H1_FAIL_FOR_FROZEN_CONTEXTUAL_CLS_CANDIDATE; independent audit PASS**. Only the pinned official train CSV was read. Official validation/test/length splits and graph dump remain unopened. This is exploratory train-only evidence, not confirmation or historical-cause evidence.

## Result

The system predicts the full schema-preserving Cypher AST skeleton with literal filter values replaced by a sentinel. It does not predict entity values or execute queries. A one-vs-rest linear logistic-loss readout was fit on frozen DistilBERT `[CLS]` features (H1 candidate B), compared with the same readout over 65,536-dimensional word unigram/bigram hashing (lexical A). Both use the same folds and train labels.

| Seed | Rows | A lexical micro / macro | B contextual micro / macro | B−A micro | Query-group bootstrap 95% CI |
|---:|---:|---:|---:|---:|---:|
| 17 | 959 | 72.37 / 72.06% | 30.87 / 30.88% | −41.50 pp | [−46.12, −36.85] pp |
| 23 | 955 | 72.98 / 73.23% | 28.38 / 29.09% | −44.61 pp | [−49.31, −39.98] pp |
| 29 | 964 | 73.13 / 72.67% | 26.87 / 27.29% | −46.27 pp | [−50.79, −41.74] pp |

The frozen H1 threshold required at least +3 pp mean delta and positive lower CI. All three paired query-group bootstrap intervals are far below zero. This candidate therefore fails its registered H1 screen.

## Method and costs

- Model: `distilbert/distilbert-base-uncased`, revision `12040accade4e8a0f71eabdb258fecc2e7e948be`, official Hub metadata Apache-2.0, public/ungated.
- Verified checkpoint artifacts: hashes are recorded in `run_manifest.json`; safetensors checkpoint 267,954,768 bytes.
- Python 3.12, torch 2.6.0+cpu, transformers 4.46.3, NumPy 2.5.5, scikit-learn 1.6.1; CPU-only, one thread, fp32, max length 128, batch 32.
- Tokenization plus frozen encoder over all 2,905 train rows took 91.10 seconds; three linear readout fits took 26.20–27.33 seconds each. Energy and method-isolated fresh-process RSS were not measured.
- Full single-example tokenizer→encoder→decoder latency was not measured. These extraction/readout times are not an H2 deployment claim.

## Independent audit

[`verify_r27_contextual_h1.py`](../../scripts/verify_r27_contextual_h1.py) independently recomputed all three seed accuracies, paired query-group bootstrap CIs, and leakage/target-hash checks. It reports `PASS_INDEPENDENT_AUDIT`: zero exact-query overlap, zero duplicate-NL overlap, zero unsupported validation labels, and zero target hash mismatches. Only row IDs, label IDs, correctness indicators and SHA-256 hashes are stored; no raw NL/query text or dense embeddings are archived.

## H/T/D/C/U disposition

- **H:** This frozen DistilBERT CLS feature plus linear readout improves the fixed output mechanism over lexical features.
- **T:** Fixed train-only group folds, pinned teacher, same linear readout, independent group bootstrap.
- **D:** **FAIL for this specific representation/readout candidate**; B is ~42–46 pp below A on every seed, opposite the required +3 pp.
- **C:** Pretraining objective/embedding geometry may not separate these 400 schema outputs; the 768-D representation and unregularized/default linear optimization may be mismatched; lexical phrases may directly encode query operators. These are candidate explanations, not proven causes.
- **U:** Previously inspected train source, within-skeleton split; no entity-value prediction, unseen-schema composition, official test, graph execution, H2/H3, energy, fresh-process RSS or end-to-end latency.

This does not reject all contextual representations or WFA. A next representation candidate must be materially distinct (e.g. task-supervised token/slot extraction or a different structured target) and use a fresh, separately frozen protocol. Do not tune this run against the same folds. Overall goal remains active.
