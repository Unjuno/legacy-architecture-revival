# R104 fit-only generation and full audit, attempt 002

Date: 2026-12-08 UTC
Status: `PASS_FIT_FILE_AUDIT`; development and confirmation remain ungenerated.

## H / T / D / C / U

- **H:** The frozen fit-only writer produces exactly the registered 12,000 clusters, balanced across 24 ordered schemas × two orientations, with unique IDs and labels matching an independently implemented one-step rule oracle.
- **T:** Generate fit only from committed manifest v3 and audit every JSONL row with `scripts/verify_r104_fit_generation.py`.
- **D:** Pass iff 12,000 rows, 48 cells ×250, all graph/rule/template/query invariants, independently derived TRUE/UNKNOWN labels, 192,000 globally unique entity IDs, 96,000 fact IDs, 24,000 query IDs, and no verifier errors.
- **C:** Generator and verifier share the task contract and text manifest; their closure algorithms differ. Synthetic stipulated text does not establish natural-language validity or generalization.
- **U:** Full-file generation/oracle validity does not establish natural-language validity, H1 quality, H2 transfer, H3 executor superiority or historical cause. The fit heads below are training-cost evidence only and were not evaluated.

## Outcome

The first command attempt exited 127 because `/usr/bin/time` is unavailable; it stopped before the generator ran and wrote no data. That failed attempt is retained at [attempt 001](../r104_fit_generation_20261208_r1/attempt001_failure.json). Attempt 002 used Bash's built-in `time` and succeeded:

- 12,000 clusters; 250 rows in each of 48 schema/orientation cells.
- Independent audit: `PASS_FIT_FILE_AUDIT`, zero errors.
- Unique entities/facts/queries: 192,000 / 96,000 / 24,000; no cross-cluster entity reuse.
- Uncompressed JSONL: 44 MiB, SHA-256 `0e2655196aad749a7b37d1b2c52041d848fbce6e59cdaa30caf87264da0d8a0f`; lossless deterministic gzip archive is retained as `fit.jsonl.gz` (5.0 MiB). The compressed file was decompressed and independently audited again; the replay report matched byte-for-byte.
- Generation: 1.123 s wall, 0.885 s user, 0.236 s system. Full independent audit: 1.126 s wall, 0.938 s user, 0.188 s system. A separate profiled full audit measured 1.191 s wall, 1.025 s user, 0.166 s system and 49,272 KiB child peak RSS. The first profile wrapper itself failed after the audit because of a relative-path bug; that attempt is retained in `profile_attempt001_failure.json`.

The compressed data were decompressed to a temporary file and passed through the independent verifier again; its output was byte-identical to the archived audit report. A separate one-row ONNX/tokenizer integration smoke produced 384-dimensional token states and the registered 1,536-dimensional ordered-pair feature, with no labels used, fitting, or scoring. This confirms only implementation wiring.

The independent [head artifact audit](head_artifact_audit.json) reports `PASS_FIT_HEAD_ARTIFACT_AUDIT` for all nine serialized seed/system pairs and the sparse vectorizers, including their class sets, feature dimensions, and frozen logistic settings. This audit made no predictions. The registered fit-only heads for sparse F, B-mean and B-pair were then trained on all 96,000 fit facts using seeds 17/29/43. No predictions, metrics, or dev/confirmation access occurred. Replicate attempt 003 took 34.981 s wall, 103.036 process CPU-seconds and peak RSS was 2,702,664 KiB (2.58 GiB). TF-IDF transformation took 5.83 s; encoder inference over 32 deduplicated marked texts took 0.49 s. B-pair head fitting took 15.22 s total across its six relation/direction fits; all nine seed/system pairs completed without warnings. Per-head timings and serialized heads are retained under `head_fit_profile_attempt002/` and `head_fit_profile_attempt003/`. An earlier attempt stopped before any head fit because the runner unpacked four encoder return values as three; it is recorded in `head_fit_profile_failure.json`.

## Cost and next gate

Fit generation plus independent verification used 2.059 process CPU-seconds as recorded by Bash (rounded sum of user/system from both commands). That is not the whole-study budget. R63's run 006 measured its 4,800-cluster, three-seed MiniLM full-path timing on 200 clusters at approximately 23.2–23.4 s per seed; linear extrapolation for both R104 B-mean and B-pair across the full dev set is about 3,370 s, before sparse/A/O scoring, fitting, and orchestration. R104 fit plus all registered head training was measured at 34.981 s wall, 103.036 process CPU-seconds and 2.58 GiB peak RSS. This suggests the fixed 21,600 process CPU-second / 12 GiB study caps are plausible, but the projection remains uncertain and full-path R104 timing is not measured. Amendment 003 records the bounded pre-dev budget judgment. Development remains ungenerated until the complete scoring runner and its hashes are committed; confirmation remains closed.

Reproduction (Python environment must match the registered packages; exact source hashes are in `SHA256SUMS`):

```bash
python experiments/r104_role_aware_pooling/generate_fit.py \
  --split fit \
  --output results/r104_fit_generation_20261208_attempt002/replay.jsonl
python scripts/verify_r104_fit_generation.py \
  --fit results/r104_fit_generation_20261208_attempt002/replay.jsonl
python scripts/smoke_r104_onnx_feature_mechanics.py \
  --fit results/r104_fit_generation_20261208_attempt002/replay.jsonl \
  --model-dir /path/to/pinned/all-MiniLM-L6-v2-onnx \
  --runtime-deps /path/to/onnxruntime-dependencies \
  --tokenizer-deps /path/to/tokenizers-0.23.3
```
