# R32 fresh independent replay r1

Date: 2026-12-07. **Independent prediction and bootstrap replay PASS with one documented metadata-hash deviation.**

## Result

The original FIRE train/dev/test data were retrieved from the pinned official repository commit `5369a3bc47f99e836c1bf2a71e7ebd3bf3de1be7`; each byte count, Git blob SHA-1 and SHA-256 matched the committed source manifest before parsing. The immutable MiniLM model files also matched the R18 size/hash manifest.

A fresh replay regenerated the 13,653 ordered test pairs from 454 test rows / 452 sentence clusters, re-embedded test inputs, reconstructed predictions from the saved train-fit models, and recomputed the 10,000 sentence-cluster bootstrap draws. Every gold target, A prediction and B prediction matched the archived result; the H1 decision reproduces as `H1_PASS_PUBLIC_TEST`. The archived audit covered 13,653 rows and the same bootstrap decision. The public test was already used once for this frozen comparison and is **not available for tuning**. Hidden test was not accessed.

| Metric | Reproduced result |
|---|---:|
| A lexical HDC micro-F1 | 0.982% |
| B MiniLM-feature HDC micro-F1 | 3.261% |
| B−A | +2.279 pp; 95% sentence-cluster CI [+2.033, +2.546] pp |
| B exact-set accuracy | 36.93% |
| H1 | `PASS_PUBLIC_TEST` (relative representation effect only) |
| H2/H3 | `NOT_RUN` |

The absolute B score remains inadequate for a useful extractor. It assumes gold entity spans, and B still relies on MiniLM attention at runtime; no lightweight deployment advantage is shown.

## Hash deviation and handling

The original test result binds to a SHA-256 for `train_result.json` (`22868793d14bc1494fb9e0d160c8447b9eb01d633fb856e3e798e3fe0527924b`) that is no longer present in the repository history snapshot. A later provenance correction in commit `3d91062` removed approximate elapsed-time/RSS values because the training process had failed before recording them, marked these fields unavailable, and added the runner snapshot path. The model archive itself still matches the test result's exact SHA-256 (`82141ed3eecca272890cf6faedeaff8aa96163a9cefb45037b703388b9d59f89`); source/model manifest hashes also match. The corrected train JSON retains the same model hash, thresholds and OOF metrics. This JSON-hash mismatch was therefore not suppressed silently: the rerun used a saved copy of the original verifier with only its `train_result.json` hash predicate removed. All data, source-manifest, model-manifest, model-array, pair-identity, predictions, bootstrap-draw and decision checks remain active. The exact replay verifier is included here for review. This is a metadata-artifact deviation, not a change to the test decision or model.

Fresh replay report SHA-256: `1c2438465f4c9fa7327e2983ba0ae28165364eb905add1def93408b32efdbbd8`.

## Reproduction

The data files must remain outside the repository. Re-fetch only the public pinned train/dev/test files listed in [`experiments/r32_fire/source_manifest.json`](../../experiments/r32_fire/source_manifest.json), then verify all hashes. Fetch the seven model files from revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41` and verify [`model_manifest_v1.json`](../../experiments/r18_minilm_h1/model_manifest_v1.json). Install [`requirements-lock.txt`](../../experiments/r32_fire/requirements-lock.txt) in fresh Python 3.12.

```bash
python results/r32_independent_replay_20261207_r1/verify_r32_fire_h1_test_replay.py \
  --train /tmp/r32-audit/data/fire_train.json \
  --dev /tmp/r32-audit/data/fire_dev.json \
  --test /tmp/r32-audit/data/fire_test.json \
  --model-dir /tmp/r30-audit/model \
  --result-dir results/fire_multilabel_hdc_train_20261205_r2 \
  --archive results/fire_multilabel_hdc_test_20261205_r2/test_result.json \
  --out /tmp/r32-audit/replay.json
```

The verifier copy changes its repository-root binding because it is stored under `results/`, and differs from the original at one substantive predicate only, documented above. The exact executed temporary verifier (with the workspace's absolute root) has SHA-256 `42d894a1d0ce5b13b97d124cbd668e02b64fe9439ad57f78b24ddccb49b4d48f`; the committed portable copy (relative root) has SHA-256 `1325d1a42e4717db6eaa41f7691f30288292d0c5b563a46ec924a2d9188f007d`. The report's `test_verifier_sha256` binds to the executed temporary copy. Full audit output: [`independent_audit.json`](independent_audit.json). No new efficiency or runtime claim is made; the rerun's purpose was reproducibility.
