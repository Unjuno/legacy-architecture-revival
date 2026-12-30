# R75 pinned MiniLM asset acquisition audit — attempt 001

Status: **PASS_ALL_PINNED_ASSETS; NO MODEL INFERENCE OR CORPUS ACCESS** (2026-12-07).

## H / T / D / C / U

- **H:** The exact public MiniLM artifacts pinned by the repository manifest can be retrieved and match their expected size and SHA-256 digest.
- **T:** Fetch each file at the immutable Hugging Face revision named in `experiments/r18_minilm_h1/model_manifest_v1.json` into a temporary directory, then compare all file sizes and hashes.
- **D:** PASS requires every manifest artifact to match both expected bytes and SHA-256. All seven artifacts pass.
- **C:** Hash/size agreement proves byte identity with the manifest, not that the ONNX runtime can load or execute the model correctly. The manifest itself is project-authored and its source/hashes are not a second independent artifact review.
- **U:** This is asset-readiness only. The model was not loaded or invoked; no text, data, corpus rows, model fit, predictions, or R75 run were accessed. The 140 independent semantic reviews remain mandatory before corpus generation and model inference.

## Result

All seven files for `sentence-transformers/all-MiniLM-L6-v2`, immutable revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, match the pinned manifest, including the 23,046,789-byte AVX2 quantized ONNX encoder. Declared license is Apache-2.0. Assets were placed in a temporary directory outside the repository and are not included in Git. Full per-file expected/actual hashes and retrieval URLs are recorded in [`assets.json`](assets.json).

## Reproduction

```bash
python scripts/audit_faustus_r75_model_assets.py \
  --model-dir /tmp/legacy_r75_minilm_model_reproduction \
  --report /tmp/r75_model_asset_audit.json
```

The script uses Python's standard library, retrieves only manifest-listed files at the immutable revision, refuses to overwrite a report or pre-existing partial download, and preserves failed partial downloads for inspection. Do not run the R75 model until the independent registry review, corpus audit, and experiment stage gates pass.
