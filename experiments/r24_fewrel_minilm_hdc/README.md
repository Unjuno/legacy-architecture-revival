# R24 MiniLM-to-HDC train-only screen

Protocol: [`research/R24_FEWREL_MINILM_HDC_PLAN.md`](../../research/R24_FEWREL_MINILM_HDC_PLAN.md). R24 uses only the pinned FewRel training data and excludes source IDs from both R22 and R23. Public validation and hidden test stay closed.

Install the hash-locked dependencies in a fresh Python 3.12 environment:

```bash
python -m pip install --require-hashes -r experiments/r24_fewrel_minilm_hdc/requirements-lock.txt
```

The locally cached model assets at `/tmp/legacy_r18_minilm_model` are accepted only if every R18 manifest hash matches. No hosted API or paid resource is used. Run after protocol, runner, verifier, manifests and lock file are committed:

```bash
python experiments/r24_fewrel_minilm_hdc/runner.py \
  --data /tmp/fewrel_train_wiki.json \
  --model-dir /tmp/legacy_r18_minilm_model \
  --output results/fewrel_minilm_hdc_20261205_r1/train_only.json
python scripts/verify_r24_fewrel_minilm_hdc.py \
  --data /tmp/fewrel_train_wiki.json \
  --model-dir /tmp/legacy_r18_minilm_model \
  --archive results/fewrel_minilm_hdc_20261205_r1/train_only.json \
  --report results/fewrel_minilm_hdc_20261205_r1/independent_audit.json
```

The FewRel corpus is CC BY-SA 4.0; do not commit sentence payloads. R24 is a train-only development screen and cannot confirm performance on the official validation or hidden test.


## Recorded outcome

The independent train-only replay passes. H1 meets the registered training-screen thresholds (+12.38 pp B−A, 95% CI +9.47 to +15.25; B=74.40%). H3 fails its joint speed criterion: B−C is −1.58 pp (CI −2.58 to −0.55) and C/B full-path ratio is only 1.051× (CI 1.046–1.055). See [`results/fewrel_minilm_hdc_20261205_r1/README.md`](../../results/fewrel_minilm_hdc_20261205_r1/README.md). These are training-only development results; validation/test remain closed and H2 is NOT_RUN.
