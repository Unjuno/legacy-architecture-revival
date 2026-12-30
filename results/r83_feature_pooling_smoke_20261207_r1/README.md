# R83 ordered-span feature-pooling smoke r1

Date: 2026-12-07. **`PASS_FEATURE_SHAPE_ONLY`; no model quality score.** The pinned BGE encoder produced the planned CLS plus two ordered proposition-span mean vectors for four hand-authored strings.

## Scope and result

Model: `BAAI/bge-small-en-v1.5`, immutable revision `5c38ec7c405ec4b44b94cc5a9bb96e735b38267a`. The feature matrix shape is `[4, 1152]` (3 × 384), all values finite. One batch's first-forward time was 0.266 s with two CPU threads; maximum process RSS was 410,212 KiB. This is a one-shot resource smoke on the same virtualized x86_64 KVM CPU environment and is not a benchmark timing or end-to-end result.

Reproduce after the pinned model is available locally:

```bash
python scripts/r83_feature_pooling_smoke.py --model-dir /tmp/r83_bge_small_en_v1_5 > results/r83_feature_pooling_smoke_20261207_r1/run.json
```

The captured [`run.json`](run.json) SHA-256 is `6fbd3dbef709df1d51ff907e52fb8b227f6edd6073e574b8d700d50f3b4c2851`. Runner SHA-256: `79fd25bcd1449d5ca1885ec5a4708fbd7a9bb4b49bbbb6f35603b29da98427f9`; encoder SHA-256: `680efc5da0a5b531c9d518d63da2f0149393145c8753c779c965403ca3eb84f6`.

## Preserved failed attempt

Attempt 001 failed before model loading because a directly invoked script could not import the `experiments` package. Its empty stdout and cause are preserved in [attempt 001](../r83_feature_pooling_smoke_20261207_attempt001/README.md). The runner now inserts the repository root into `sys.path`.

## H / T / D / C / U

- **H:** the frozen local encoder can extract CLS plus the two candidate-alias span vectors on the candidate cue forms.
- **T:** run the feature-pooling smoke over four fixed strings, retrieve two mention spans with offset mappings, pool them in candidate-pair order, and check shape/finite values only.
- **D:** `PASS_FEATURE_SHAPE_ONLY`. The feature contract is mechanically viable on four inputs.
- **C:** four hand-authored strings do not establish semantic correctness, classifier adequacy, full data-path correctness, stable latency, memory under full split processing, or a speed advantage.
- **U:** no labels, accuracy, training, corpus, H1/H2/H3, energy, or serving-path comparison were measured.

Overall objective remains ACTIVE; R83 is pre-data and unregistered.
