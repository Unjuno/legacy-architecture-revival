# R30 FewRel public-validation HDC confirmation

Protocol: [`research/R30_FEWREL_VALIDATION_HDC_CONFIRMATION_PLAN.md`](../../research/R30_FEWREL_VALIDATION_HDC_CONFIRMATION_PLAN.md). This experiment is preregistered but **NOT_RUN**. The public validation set was not downloaded or parsed when these files were prepared. Do not retrieve `test_wiki.json` or any hidden test.

Use FewRel 1.0 author's pinned repository commit `278a2315d2138810a379cd8d5718914dc56e2582`, license CC BY-SA 4.0. The train/validation blobs, byte counts, class counts, and model manifest are in `source_manifest.json`. Download only `data/train_wiki.json` and `data/val_wiki.json` from that immutable commit. Verify Git blob SHA-1 and byte counts before parsing. Record validation SHA-256 in the manifest and commit the finalized source receipt before running episodes. Keep payload files outside the repository.

Dependencies reuse the exact R24 lock at [`../r24_fewrel_minilm_hdc/requirements-lock.txt`](../r24_fewrel_minilm_hdc/requirements-lock.txt); R24 in turn pins the R18 ONNX embedding runtime. Requires Python 3.12 and the validated model artifact directory `/tmp/legacy_r18_minilm_model` (all files must match `experiments/r18_minilm_h1/model_manifest_v1.json`). No API or paid compute is used.

After the protocol/code/source receipt are committed and hashes verified:

```bash
python experiments/r30_fewrel_validation_hdc/runner.py \
  --data /tmp/fewrel_val_wiki.json \
  --train-data /tmp/fewrel_train_wiki.json \
  --model-dir /tmp/legacy_r18_minilm_model \
  --output results/fewrel_validation_hdc_20261205_r1/validation_predictions.json
python scripts/verify_r30_fewrel_validation_hdc.py \
  --data /tmp/fewrel_val_wiki.json \
  --train-data /tmp/fewrel_train_wiki.json \
  --model-dir /tmp/legacy_r18_minilm_model \
  --archive results/fewrel_validation_hdc_20261205_r1/validation_predictions.json \
  --report results/fewrel_validation_hdc_20261205_r1/independent_audit.json
```

Archive no sentence payloads. Preserve prediction IDs, raw outputs, timings, audit, environment, SHA manifests, and all failed attempts. Public validation is development evidence, not blind confirmation.
