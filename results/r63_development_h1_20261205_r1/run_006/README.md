# R63 development H1 — run 006

## Registered question

Does a frozen MiniLM contextual representation improve exact relation plus source-direction extraction over the train-only cue parser when both feed the same fixed typed one-step graph executor (H1)? Sparse TF-IDF and gold-structure controls are included. This is a synthetic controlled development experiment, not an H2 transfer result, an H3 architecture comparison, or evidence about historical failure causes.

## Status and result

**H1: FAIL; independent replay: PASS (zero errors).** Run 006 is the authoritative result because it has valid descriptive path timings; run 004 and run 005 independently reproduce the same predictions but preserve earlier timing implementation failures. Run 006 predictions are byte-identical to run 004 (SHA-256 `675a6418b2f2031f1138a428753113f81aae1620242ed8a0dc167f072ceeed48`). The independent audit recomputed all answers and metrics from the saved predictions and input graphs.

| System | Exact query-answer accuracy | Relation accuracy | Direction accuracy | 8-way edge macro-F1 |
|---|---:|---:|---:|---:|
| A — cue parser | 62.198% | 87.594% | 50.013% | 36.510% |
| F — sparse TF-IDF + logistic heads | 67.927% | 100.000% | 62.375% | 56.585% |
| B — frozen MiniLM + logistic heads | 58.375% | 100.000% | 43.568% | 36.548% |
| O — gold structure diagnostic | 100.000% | 100.000% | 100.000% | 100.000% |

The primary paired B−A query-answer difference is **−3.823 percentage points**, cluster-bootstrap 95% percentile CI **[−4.604, −3.010] pp** (10,000 resamples, fixed seed 64311). B−F is −9.552 pp (95% CI [−10.271, −8.833] pp); B−O is −41.625 pp (95% CI [−42.156, −41.094] pp). Parser accuracy is 4,800/4,800 rules and 9,600/9,600 queries. The frozen H1 readiness gates were met (A <90%, O=100%); the performance criteria were not. The contextual encoder gets all relations right but performs worse than chance on direction, which limits downstream path answers. The sparse lexical baseline is strongest on this task.

## Hypothesis ledger

- **H:** MiniLM features improve downstream exact answers over A under the fixed executor.
- **T:** score the preregistered 4,800-cluster dev set against A/F/O, three seeds, with paired cluster bootstrap.
- **D:** require B−A ≥3 pp, CI lower bound >0, B edge macro-F1 ≥0.85, B answer accuracy ≥0.90, and O=100%.
- **C:** direction labels depend on local template and entity order; exact lexical patterns may encode this more directly than frozen semantic embeddings. Relation and direction may have different representation difficulty.
- **U:** one generated formal task; 4 held-out surface template IDs per family; odd stipulated composition axioms; one primary human semantic reviewer (no independent human agreement); no external real-data validation. MiniLM pretraining overlap with common vocabulary unknown. Development data only; confirmation unopened. Failure rejects this frozen feature/readout for this task, not contextual models or classical architectures generally.

## Descriptive runtime (not a speed confirmation)

The preregistered first 200 development clusters were timed on one CPU host, including all eight fact inputs, shared rule/query parsing, graph construction, and executor/decode. CPU model, clock governor, and energy meter were unavailable; ONNX Runtime CPUExecutionProvider, MiniLM quantized AVX2 ONNX, batch 1, at most three threads. Values are descriptive only and cannot establish an architecture-level speed advantage.

| System | Batch-one p50 per cluster | p95 | Throughput |
|---|---:|---:|---:|
| A | 0.091 ms | 0.106 ms | 10,690 clusters/s |
| F | 5.06–5.16 ms | 5.56–6.16 ms | 185–194 clusters/s |
| B | 117.06–118.16 ms | 129.86–133.64 ms | 8.54–8.62 clusters/s |
| O | 0.040 ms | 0.059 ms | 20,731 clusters/s |

B's complete runtime additionally carries the 23,046,789-byte quantized MiniLM ONNX file and 466,247-byte tokenizer. The reported whole-process peak RSS was 1,393,680 KiB, mostly associated with model scoring/training; it is not a separate serving-only peak. Offline exact-string embeddings covered 134,400 rows but only 48 distinct entity-normalized strings; they were computed once each in 0.51 s ONNX time and mapped back to repeated rows. This corpus-specific duplicate reuse is an offline preprocessing optimization, not a runtime dependency or a performance result. Energy is `NOT_MEASURED`.

## Reproduction

Use Python 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0, ONNX Runtime 1.32.0, tokenizers 0.23.3. The cached model asset hashes and full environment are in `run_metadata.json`.

```bash
python experiments/r63_text_to_graph/run_development_h1_v1.py \
  --train results/r63_train_feasibility_20261205_r5/train.jsonl \
  --dev results/r63_development_h1_20261205_r1/development.jsonl \
  --model-dir /path/to/pinned/all-MiniLM-L6-v2-onnx \
  --output-dir results/r63_development_h1_20261205_r1/reproduction \
  --offline-batch-size 128

python scripts/verify_r63_development_h1_v1.py \
  --train results/r63_train_feasibility_20261205_r5/train.jsonl \
  --dev results/r63_development_h1_20261205_r1/development.jsonl \
  --predictions results/r63_development_h1_20261205_r1/reproduction/predictions.jsonl \
  --metrics results/r63_development_h1_20261205_r1/reproduction/metrics.json \
  --report results/r63_development_h1_20261205_r1/reproduction/independent_verification.json
```

The exact preregistration, implementation/runtime corrections, run 004–006 raw predictions, metrics, model heads, environment, failed verification attempts, and audit report are retained here. Checksums are in `SHA256SUMS.txt`. Overall research goal remains **ACTIVE**. Confirmation is not authorized by this development run; next work should diagnose the direction failure without tuning on this dev set, then register a fresh split/experiment or move to another candidate.

## Post-score direction error analysis

A frozen, descriptive breakdown grouped facts into 16 relation × held-out fact-template × gold mention-order cells. Within each cell, the generated text assigns one gold direction; this is a diagnostic of template-level generalization, not a causal estimate over independently sampled templates. A is correct on 8/16 cells, F on 10/16 for every seed, and B on 7/16 for every seed. All systems classify each cell's relation consistently (F/B 100% overall; A's contains cues fail on two cells). This confirms B's direction problem is systematic across held-out template cells rather than arising from entity ID instability. The script and full counts are in [`scripts/analyze_r63_h1_direction_errors.py`](../../../../scripts/analyze_r63_h1_direction_errors.py) and [`analysis/direction_error_strata.json`](../analysis/direction_error_strata.json). This post-score analysis did not change the frozen result, fit a new model, select thresholds, or filter examples.
