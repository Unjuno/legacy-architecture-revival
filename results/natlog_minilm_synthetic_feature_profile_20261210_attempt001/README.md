# MiniLM synthetic feature resource profile attempt001

Status: **PASS_SYNTHETIC_MINILM_FEATURE_PROFILE_ONLY**. The exact pinned model weight was verified before load. All inputs were synthetic; no WHiC/FraCaS rows or WordNet files were accessed. No accuracy, H1, H2, or H3 result was produced.

## Measurements

- Model: `sentence-transformers/all-MiniLM-L6-v2`, commit `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, Apache-2.0 per pinned Hub API metadata. `model.safetensors` is 90,868,376 bytes and SHA-256 `53aa51172d142c89d9012cce15ae4d6cc0ca6895895114379cacb4fab128d9db`; observed bytes/hash match. Selected tokenizer/config files bring the locally used asset bundle to 91,567,205 bytes.
- Direct PyTorch CPU inference, 5 threads. Model load took 0.690 s after Python/library imports. Process peak RSS was 592,476 KiB.
- Target-span output is the mean of final hidden states over subword tokens overlapping the one unique exact target occurrence. A directed pair concatenates ordered left and right 384-dimensional vectors, yielding 768 features. This is a project representation choice, not SentenceTransformers' standard sentence pooling.
- On 192 synthetic contexts, batch 1 processed 85.2 contexts/s (2.252 s); batch 8 processed 241.1/s (0.796 s); batch 32 processed 237.3/s (0.809 s).
- Full synthetic feature cache: 12,000 pairs / 24,000 contexts, 12,000 × 768 float32 features (36,864,000 bytes), extracted at batch 32 in 99.403 s: 120.72 pair rows/s. Feature hash: `9febaff591d2b7ddcbf7e78ee7e8eb5bd4be81196f44cebdb826ad42e0e08912`.
- Five logistic heads took 5.315–6.144 s each at `max_iter=200`; **all five hit the iteration cap and emitted convergence warnings**. Treat these only as capped-run cost observations, not converged training time or head-quality results.

## Interpretation and limits

This improves the resource accounting: feature extraction took about 99.4 s for a synthetic cache of this chosen size, before any WHiC data load, leak filtering, dev selection, H1 evaluation or statistical analysis. The actual WHiC row count and text lengths have not been inspected; do not multiply this profile into a claimed total budget without that information. Target-only pooling and left/right concatenation are unvalidated project choices; pooling comparisons or task performance would require a separate frozen experiment.

The profile excludes parser, real lexical lookup, online full-route serialization, I/O, and energy measurement. CPU timing depends on this 5-vCPU virtual machine. The 12k random synthetic labels did not yield converged logistic heads at 200 iterations. No model file is stored in the repository; use the pinned source and verify its hash before loading.

## Reproduction

Use the versions in `requirements.lock`. Fetch only the six model/tokenizer files listed in `asset_metadata.json` at the exact revision into `/tmp/legacy-minilm-1110a243`; verify `model.safetensors` size and digest. Set `OMP_NUM_THREADS=5 OPENBLAS_NUM_THREADS=5 MKL_NUM_THREADS=5`, then run:

```sh
python experiments/natlog_h1/run_minilm_synthetic_feature_profile.py
python experiments/natlog_h1/verify_minilm_synthetic_feature_profile.py results/natlog_minilm_synthetic_feature_profile_20261210_attempt001/raw_output.json
```

Raw model feature tensors are not included; the hash and deterministic generator allow replay without publishing model weights.
