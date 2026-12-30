# RAMS train-only span-width diagnostic — 2026-12-08

Status: **EXPLORATORY TRAIN-ONLY DESIGN DIAGNOSTIC; no model fit and no dev/test annotation access.** This follow-up was authorized by the failed width-5 candidate gate before any training. It preserves the failed attempt; it does not replace it.

## H / T / D / C / U

- **H:** A wider fixed span cap can recover nearly all train gold links with an affordable increase in the number of candidate spans relative to width 5.
- **T:** Count only train gold-link span widths and analytically enumerate candidate spans at fixed caps. Do not inspect role strings, example text, or any dev/test annotations.
- **D:** Report coverage and candidate-span counts by cap. This is a design-feasibility result, not a model score. Any cap change must be frozen in an amendment before fitting, and test coverage remains unknown until final evaluation.
- **C:** Training span widths may not represent dev/test. Wider candidate sets increase false-positive opportunities and interaction cost; candidate-count ratio alone does not fully predict model runtime.
- **U:** No model outputs, dev/test labels, per-role widths, source IDs, or text are retained. Train-only width distribution is used to scope a fixed task condition, so the resulting protocol is explicitly in-sample for candidate design.

## Results

The train split contains **17,026** argument links; all are in range and within a single sentence. Width distribution: 1: 9,418; 2: 4,201; 3: 1,484; 4: 786; 5: 414; 6: 259; 7: 129; 8: 98; 9: 75; 10: 46; 11: 33; 12: 18; 13: 17; 14: 12; 15: 5; 16: 3; 17: 3; 18: 4; 19: 7; 20: 3; 21+: 11. Maximum observed width is 50.

| Candidate width cap | Gold links representable | Coverage | Candidate spans | Relative to width 5 |
|---:|---:|---:|---:|---:|
| 5 | 16,303 / 17,026 | 95.7536% | 4,564,221 | 1.00× |
| 8 | 16,789 / 17,026 | 98.6078% | 6,889,149 | 1.51× |
| 10 | 16,910 / 17,026 | 99.3185% | 8,273,767 | 1.81× |
| 12 | 16,961 / 17,026 | 99.6187% | 9,531,426 | 2.09× |
| 16 | 16,998 / 17,026 | 99.8355% | 11,688,403 | 2.56× |
| 24 | 17,016 / 17,026 | 99.9413% | 14,761,875 | 3.23× |
| 32 | 17,023 / 17,026 | 99.9824% | 16,592,814 | 3.64× |

The preregistered width-5 gate remains `FAIL_CANDIDATE_CONDITION`. Cap 16 is the largest evaluated cap that reaches at least 99.5% train-link coverage while staying below 3× the width-5 candidate count; it covers 99.8355% of train links at 2.56× the candidate count. The remaining 28 train links (0.1645%) exceed cap 16. A potential amendment to cap 16 must keep them in the official full-link evaluation as unavoidable false negatives, report the eligible-width metric separately, and not use dev/test to select this cap. This narrower task would be explicitly qualified and would not match the paper's width-5 comparison.

This does not authorize training. The original failed result and this diagnostic are both preserved; a dated preregistration amendment and final cross-reference are required before fitting.

## Reproduction

- Data: official RAMS 1.0c archive, SHA-256 `cbcbec6759d520afe565d065c8086925120a42609bd0ad8ed7f49f0ccd68b54`.
- Train-only script: [`scripts/analyze_rams_train_span_widths.py`](../../scripts/analyze_rams_train_span_widths.py).
- Command: `python scripts/analyze_rams_train_span_widths.py /path/to/RAMS_1.0c.tar.gz`.
- Synthetic fixture: `python scripts/analyze_rams_train_span_widths.py --self-test` → PASS.
- The report contains only aggregate width and candidate-count statistics.
