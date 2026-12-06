# R18 MiniLM relation representation study

The frozen protocol is in [`research/R18_MINILM_RELATION_REPRESENTATION_PLAN.md`](../../research/R18_MINILM_RELATION_REPRESENTATION_PLAN.md), with a pre-data implementation amendment and semantic review alongside it. Template strings and model artifact hashes are frozen in this directory. The model is an offline feature builder; do not treat its Transformer runtime as a lightweight serving path.

Install the complete hash-locked dependency closure using `python -m pip install --require-hashes -r experiments/r18_minilm_h1/requirements-lock.txt` in a fresh Python 3.12 environment. `requirements.txt` is the direct-dependency input used to generate that lock. Generate inputs only after the generator and verifier commits are recorded:

```bash
python experiments/r18_minilm_h1/generate_data.py \
  --output-dir results/r18_minilm_h1_20261204_r1/data
```

Run validation first. It reads only `train.jsonl` and `validation.jsonl`; it must not read or score `test.jsonl`:

```bash
python experiments/r18_minilm_h1/run_candidate.py \
  --split validation \
  --input-dir results/r18_minilm_h1_20261204_r1/data \
  --model-dir /tmp/legacy_r18_minilm_model \
  --output-dir results/r18_minilm_h1_20261204_r1/validation
python scripts/verify_r18_minilm.py \
  --input-dir results/r18_minilm_h1_20261204_r1/data \
  --model-dir /tmp/legacy_r18_minilm_model \
  --run-dir results/r18_minilm_h1_20261204_r1/validation \
  --report results/r18_minilm_h1_20261204_r1/validation/independent_audit.json
python scripts/prepare_r18_test_gate.py \
  --audit results/r18_minilm_h1_20261204_r1/validation/independent_audit.json \
  --output results/r18_minilm_h1_20261204_r1/validation/test_gate.json
```

Only if the independent validation audit says `PASS_CANDIDATE_ADEQUACY` may the test run proceed. The gate-envelope script refuses any other audit state. Pass its output to the test runner; it checks the exact source, model, training and validation artifacts before it opens the test split:

```bash
python experiments/r18_minilm_h1/run_candidate.py \
  --split test \
  --input-dir results/r18_minilm_h1_20261204_r1/data \
  --model-dir /tmp/legacy_r18_minilm_model \
  --output-dir results/r18_minilm_h1_20261204_r1/test \
  --validation-report results/r18_minilm_h1_20261204_r1/validation/test_gate.json
python scripts/verify_r18_minilm.py \
  --input-dir results/r18_minilm_h1_20261204_r1/data \
  --model-dir /tmp/legacy_r18_minilm_model \
  --run-dir results/r18_minilm_h1_20261204_r1/test \
  --report results/r18_minilm_h1_20261204_r1/test/independent_audit.json
```

Preserve every failed attempt in a new subdirectory. Never change frozen data, thresholds or templates after validation is inspected. Result interpretation is limited to H1 on this generated relation task; H2, H3 and historical causation remain separate.
