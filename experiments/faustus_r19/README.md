# R19 reproducible run instructions

R19 is registered in [`research/R19_FAUSTUS_MINILM_H1_PLAN.md`](../../research/R19_FAUSTUS_MINILM_H1_PLAN.md). The template audit and semantic review are frozen in [`template_manifest_v1.json`](template_manifest_v1.json) and [`research/R19_TEMPLATE_SEMANTIC_AUDIT.md`](../../research/R19_TEMPLATE_SEMANTIC_AUDIT.md). The confirmatory test is not generated unless independent validation passes.

Use a clean Python 3.12 environment and the hash-locked dependency closure from [`experiments/r18_minilm_h1/requirements-lock.txt`](../r18_minilm_h1/requirements-lock.txt). Install with:

```bash
python -m pip install --require-hashes -r experiments/r18_minilm_h1/requirements-lock.txt
```

Download the pinned `sentence-transformers/all-MiniLM-L6-v2` revision in `experiments/r18_minilm_h1/model_manifest_v1.json` outside the repository and verify every asset hash. The runner expects that local directory via `--model-dir`; no hosted model/API call occurs.

## Validation stage

The generation script is committed before input creation. The first stage creates only training statements, validation statements, and validation graph queries. It never creates `test_queries.jsonl`:

```bash
python experiments/faustus_r19/generate_data.py \
  --stage validation \
  --output-dir results/faustus_r19_minilm_h1_20261205_r1/data
```

Run the candidate and independent verifier in the locked environment. Single-thread CPU execution is used:

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python experiments/faustus_r19/run_candidate.py \
  --split validation \
  --input-dir results/faustus_r19_minilm_h1_20261205_r1/data \
  --model-dir /tmp/legacy_r18_minilm_model \
  --output-dir results/faustus_r19_minilm_h1_20261205_r1/validation_attempt_001

OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python scripts/verify_faustus_r19.py \
  --split validation \
  --input-dir results/faustus_r19_minilm_h1_20261205_r1/data \
  --model-dir /tmp/legacy_r18_minilm_model \
  --run-dir results/faustus_r19_minilm_h1_20261205_r1/validation_attempt_001 \
  --report results/faustus_r19_minilm_h1_20261205_r1/validation_attempt_001/independent_audit.json
```

If the independent audit reports `PASS_R19_VALIDATION_ADEQUACY`, package a hash-bound gate and then generate test once. Any other state leaves the test unopened:

```bash
python scripts/prepare_faustus_r19_test_gate.py \
  --audit results/faustus_r19_minilm_h1_20261205_r1/validation_attempt_001/independent_audit.json \
  --output results/faustus_r19_minilm_h1_20261205_r1/validation_attempt_001/test_gate.json

python experiments/faustus_r19/generate_data.py \
  --stage test \
  --output-dir results/faustus_r19_minilm_h1_20261205_r1/data \
  --validation-gate results/faustus_r19_minilm_h1_20261205_r1/validation_attempt_001/test_gate.json
```

Before scoring, commit the generated test input and updated manifest as a separate locked artifact. Then score once and independently replay/refit:

```bash
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python experiments/faustus_r19/run_candidate.py \
  --split test \
  --input-dir results/faustus_r19_minilm_h1_20261205_r1/data \
  --model-dir /tmp/legacy_r18_minilm_model \
  --output-dir results/faustus_r19_minilm_h1_20261205_r1/test_attempt_001 \
  --validation-gate results/faustus_r19_minilm_h1_20261205_r1/validation_attempt_001/test_gate.json

OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 \
  python scripts/verify_faustus_r19.py \
  --split test \
  --input-dir results/faustus_r19_minilm_h1_20261205_r1/data \
  --model-dir /tmp/legacy_r18_minilm_model \
  --run-dir results/faustus_r19_minilm_h1_20261205_r1/test_attempt_001 \
  --report results/faustus_r19_minilm_h1_20261205_r1/test_attempt_001/independent_audit.json \
  --validation-audit results/faustus_r19_minilm_h1_20261205_r1/validation_attempt_001/independent_audit.json
```

Do not edit the generator, thresholds, cue table, test data, or runner after the validation gate passes.

The repository command sequence follows that boundary explicitly: after the validation audit passes, generate the test artifacts, record their SHA-256 inventory, commit the untouched test JSONL plus updated manifest, then begin test scoring. Do not run test scoring in a worktree where those inputs are uncommitted.

## Outputs

The runner preserves `metrics.json`, `predictions.jsonl`, `features.npz`, `fitted_coefficients.npz`, and `tfidf_vocabularies.json`. Metrics separate train/validation/test encoding and fit time from complete graph compilation + Figure-8/Table-3 execution time. The independent verifier re-embeds text through a separate ONNX/tokenizer path, refits all three B and F heads, checks per-fact predictions, verifies the gold path queries with a direct Table-2 path matcher, and recomputes the frozen decision. Keep all files from failed attempts in new numbered directories.
