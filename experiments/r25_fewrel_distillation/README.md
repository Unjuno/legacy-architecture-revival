# R25: attention-free FewRel distillation

**Status: executed; deployment-path replay passes; H2 FAIL for this student/task screen.** The runner and original verifier were committed before execution. A post-run verifier correction and inference-context deviation are preserved in the result archive. This is a train-only held-out-source screen. FewRel validation and hidden test remain closed.

Read the [protocol](../../research/R25_FEWREL_SPARSE_DISTILLATION_PLAN.md) before running. It defines the source-ID split, excluded prior IDs, model families, H2 thresholds, uncertainties, and no-test boundary. Dataset provenance is pinned in [`source_manifest.json`](source_manifest.json); sentences must not be committed.

## Environment

Python 3.12; install the exact pins in `requirements-lock.txt` in a clean environment. The lock was inherited from the audited R24 dependency set with SciPy 1.18.1 made explicit. Use the already pinned MiniLM artifact set from R18/R24; its complete hashes are in `experiments/r18_minilm_h1/model_manifest_v1.json`. The run uses ONNX Runtime CPUExecutionProvider, one ORT thread and one BLAS/OpenMP thread, with batch size 32. Record CPU, OS, clocks if available, and all package versions in the result.

## Frozen implementation

`runner.py` verifies the official train blob and content hash, excludes every source ID in R22–R24, constructs a deterministic within-relation 80/20 source-ID split, extracts MiniLM embeddings, generates five-fold out-of-fold teacher probabilities, fits the fixed sparse hashed-feature student, fits the direct-supervision diagnostic, and records predictions and provenance. It then launches five isolated cold-process inference repetitions per primary system. The teacher path includes loading pinned ONNX assets, tokenization, encoder inference and its logistic head; the student path includes hashed feature extraction and sparse linear scoring. Validation/test are not used.

```bash
python experiments/r25_fewrel_distillation/runner.py \
  --data /path/to/official/train_wiki.json \
  --model-dir /path/to/pinned-r18-minilm-model \
  --output-dir results/fewrel_sparse_distillation_YYYYMMDD_r1
python scripts/verify_r25_fewrel_distillation.py \
  --data /path/to/official/train_wiki.json \
  --model-dir /path/to/pinned-r18-minilm-model \
  --result-dir results/fewrel_sparse_distillation_YYYYMMDD_r1 \
  --output results/fewrel_sparse_distillation_YYYYMMDD_r1/independent_audit.json
```

Do not overwrite result directories. Keep complete raw JSON, worker timing records, isolated-process RSS, archive checksums, audit report, exact command, and host environment. Store no dataset sentence text. The independent verifier rebuilds the frozen split and sparse features, independently re-embeds held-out inputs, checks every held-out prediction and cold-worker output, and recomputes the registered accuracy and latency intervals. Overall research goal remains ACTIVE regardless of this screen.
