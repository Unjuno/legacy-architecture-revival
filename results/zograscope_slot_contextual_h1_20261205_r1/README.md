# R27 slot-annotated contextual representation H1 screen (r1)

Status: **H1 FAIL for this frozen DistilBERT `[CLS]` candidate; independent audit PASS.** This is a train-only exploratory result. R27 validation rows and labels had already been used by the separate H3 screen, so this is not blind confirmation. The overall Legacy Architecture Revival goal remains active.

## Task boundary

This study predicts value-stripped Cypher AST skeletons from ZOGRASCOPE's `nl_bracketed` column. The input provides gold entity linking and typed entity/property/value slots. It does not measure raw-NL semantic parsing, entity linking, query execution, graph-answer accuracy, or unseen output structures. All validation structures occur in training; query groups and exact input strings are kept separate across train/validation.

Only the pinned 2,905-row official train CSV was read. Source SHA-256 is `b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d`; Git blob is `f126b8ad663ca81c37547650efad99247a4288ce`. Official evaluation members and Pole graph were not accessed. No raw NL/query examples or dense embeddings are stored in this archive.

## Frozen H/T/D/C/U

- **H:** Holding output inventory, train/validation rows, linear log-loss readout, optimizer settings, decoder, and AST target fixed, frozen contextual `[CLS]` features improve exact skeleton accuracy over lexical features.
- **T:** Three query-group folds (seeds 17/23/29), 400 eligible AST classes. A is the saved and independently audited R27 H3 WFA-compatible linear output readout over word/character hashes. B uses last-layer DistilBERT `[CLS]` from the same `nl_bracketed` inputs, L2-normalized to 768 dimensions, and the same `SGDClassifier(loss='log_loss', alpha=1e-5, max_iter=1000, tol=1e-4, random_state=seed)` readout. Context embeddings were calculated once for all source rows, then each train fold fitted its own classifier. Paired exact correctness is bootstrapped by exact raw `mr` query group with 10,000 resamples per seed and RNG seed `20261205`.
- **D:** PASS required mean contextual-minus-lexical micro exact gain ≥3 pp and a positive 95% lower bound in every seed. Thresholds were frozen before scoring and were not changed.
- **C:** A frozen general-purpose `[CLS]` vector may poorly encode operator, join, variable, and aggregation structure. Pretraining overlap and feature-dimension/conditioning differ; the measured intervention is the full representation interface, not a universal test of transformers.
- **U:** Oracle slot annotations and the seen 400-label inventory make this a constrained structure-selection task. The validation split was previously used for H3, making the result exploratory. This does not establish historical failure causes. The contextual runtime retains a 268 MB attention-based transformer, so it is not an attention-free system or H2 result.

## Accuracy results

| Seed | Lexical micro / macro | Contextual micro / macro | Contextual−lexical micro | Query-group bootstrap 95% CI |
|---:|---:|---:|---:|---:|
| 17 | 84.05% / 83.88% | 30.87% / 30.46% | −53.18 pp | [−57.63, −48.76] pp |
| 23 | 83.66% / 83.79% | 30.68% / 31.63% | −52.98 pp | [−57.63, −48.31] pp |
| 29 | 83.40% / 83.42% | 34.54% / 34.38% | −48.86 pp | [−53.37, −44.55] pp |

The mean of the three paired micro-accuracy differences is −51.67 pp. All 2,878 prediction pairs were independently checked; zero gold-target, baseline-output, fold, or input/query-group mismatches were found. The contextual candidate is far below the frozen +3 pp threshold on every seed. This specifically rejects the frozen DistilBERT CLS/linear-readout candidate under this oracle-slot task condition.

## Input-path and offline costs

| Seed | Context full path batch-1 p50 | p95 | p99 | Timed rows |
|---:|---:|---:|---:|---:|
| 17 | 50.89 ms | 68.75 ms | 84.06 ms | 30 |
| 23 | 48.58 ms | 66.30 ms | 69.60 ms | 30 |
| 29 | 49.16 ms | 68.60 ms | 72.65 ms | 30 |

Each timed call includes single-row tokenization, DistilBERT encoding, L2 normalization, linear readout and label decode, after three warmups. The recorded lexical WFA-compatible baseline p50 is 124–138 ms on this host, but the contextual system's model is a full attention-based teacher and loses over 48 pp exact accuracy. The latency comparison is descriptive only; it is not an H2 or lightweight architecture advantage.

Frozen model: `distilbert/distilbert-base-uncased`, revision `12040accade4e8a0f71eabdb258fecc2e7e948be`, Apache-2.0 metadata; safetensors size 267,954,768 bytes. Python 3.12.14, PyTorch 2.6.0+cpu, Transformers 4.46.3, tokenizers 0.20.3, NumPy 2.5.5, scikit-learn 1.6.1, CPU AMD EPYC 9V74, fp32, one thread. Model load took 0.63 s. Tokenization plus encoder over all 2,905 source rows took 154.89 s; readout fits took 25.32–27.11 s per seed. Energy and method-isolated RSS were not measured. These offline costs are distinct from input-path latency and are not included in an H2 claim.

## Independent audit and reproduction

`PASS_INDEPENDENT_SLOT_H1_AUDIT`: the independent Cypher parser recomputed each target hash; all three frozen partitions cover the source rows with zero query-group/input overlap and zero unsupported labels. Baseline class/target hashes match the previously audited H3 run. All prediction rows and 90 timed benchmark rows pass consistency checks. Accuracy, macro accuracy and query-group bootstrap are recomputed by `scripts/verify_r27_slot_contextual_h1.py`.

Frozen implementation commit: `49169c392b5c9ae69d4969b726d3ed2f75520eee`. Run using the repository's `.venv-r7` environment and a local-only checkpoint directory:

```bash
.venv-r7/bin/python experiments/r27_zograscope/slot_contextual_h1.py \
  --input /tmp/r27src/zograscope_train_v1.csv \
  --model-dir /path/to/pinned/distilbert-base-uncased \
  --folds results/zograscope_slot_structure_folds_20261205_r2/folds.json \
  --linear-run results/zograscope_slot_structure_h3_20261205_r1 \
  --out results/zograscope_slot_contextual_h1_20261205_r1 \
  --registered-commit 49169c392b5c9ae69d4969b726d3ed2f75520eee
.venv-r7/bin/python scripts/verify_r27_slot_contextual_h1.py \
  --input /tmp/r27src/zograscope_train_v1.csv \
  --model-dir /path/to/pinned/distilbert-base-uncased \
  --folds results/zograscope_slot_structure_folds_20261205_r2/folds.json \
  --baseline results/zograscope_slot_structure_h3_20261205_r1 \
  --run results/zograscope_slot_contextual_h1_20261205_r1 \
  --audit results/zograscope_slot_contextual_h1_20261205_r1/independent_audit.json
```

The exact checkpoint file hashes, run configuration, predictions, timings and independent audit are archived. The H1 and H3 findings remain distinct: H1 fails for this fixed CLS candidate; H3 separately fails for the linear mechanism against the small MLP. H2 remains **NOT_RUN**. Neither result settles full semantic parsing or why historical systems underperformed. Do not tune against these viewed folds and call it confirmation; continue on a fresh task.
