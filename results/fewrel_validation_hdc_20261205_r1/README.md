# R30 FewRel public-validation HDC confirmation r1

## Decision

**H1_PASS_PUBLIC_VALIDATION; H3_FAIL_NARROW_PUBLIC_VALIDATION; H2_NOT_TESTED.** Independent prediction and analysis replay passes on 120 preregistered episodes and all 6,000 queries. This is public development-split evidence, not blind confirmation. The hidden FewRel test was not accessed.

| Method | Mean episode exact accuracy |
|---|---:|
| A: lexical n-gram HDC | 70.37% |
| B: MiniLM representation → fixed HDC | 78.17% |
| C: logistic regression on the same B hypervectors | 80.15% |

The hierarchical paired H1 difference is +7.68 percentage points in class-macro B−A accuracy (relation class → seed cluster → episode bootstrap, 95% CI +1.41 to +13.76 pp). B meets the fixed 50% adequacy gate and the mean difference exceeds 3 pp, so H1 **passes on this public validation split**. B improves on A for 14 of the 16 relation classes; results remain uneven, including lower B accuracy for P155 and P361.

H3's class-macro B−C difference is −1.99 pp (95% CI −5.16 to +0.47), so noninferiority within 1 pp is not established. C is adequate (80.15%, 120/120 fits without convergence warnings). The complete-suite C/B speed ratio is 1.062× (95% CI 1.057–1.066), far below the fixed 2× requirement; H3 is **FAIL_NARROW_PUBLIC_VALIDATION**. This rejects only a speed advantage for this prototype head on this path. Both B and C still include MiniLM attention, so the comparison says nothing positive about attention-free H2.

## Interpretation and limits

R30 independently extends R24's positive training-only H1 result to 16 disjoint public validation relation classes, with a frozen encoder, projection, HDC mechanism, and thresholds. It supports the hypothesis that modern contextual representations can improve this fixed HDC mechanism for FewRel few-shot relation classification. It does not demonstrate a lightweight end-to-end runtime: B's 120-episode suite took 155.83 s versus 4.64 s for lexical HDC, largely due to 153.45 s of MiniLM encoding. C took 165.44 s because it shares the encoder path and also fits a linear classifier per episode.

The run encoded 6,186 unique examples. Model artifacts are 23,524,742 bytes; the dense projection is 30,720,000 bytes; stored bipolar vectors are 247,440,000 bytes. Whole-process peak RSS was 1,781,332 KiB; this is process-level and is not attributable to one method. Energy and pinned CPU clocks were unavailable. No comparison to a high-capacity task teacher D was made. Consequently, R30 is H1 evidence only and cannot satisfy the project's 2× inference, memory, model-size, or attention-free success criteria.

The frozen runner did not save per-query class-score vectors, so exact tie counts cannot be reconstructed from the archive. The supplementary analysis reports per-class and per-seed accuracy, confusion counts, and error source IDs, but explicitly records tie diagnostics as unavailable. This omission does not alter the preregistered accuracy or timing decisions. The public validation split may overlap with model pretraining or prior research; no uncontaminated generalization claim is made.

## Protocol and data provenance

Protocol: [`research/R30_FEWREL_VALIDATION_HDC_CONFIRMATION_PLAN.md`](../../research/R30_FEWREL_VALIDATION_HDC_CONFIRMATION_PLAN.md), committed with runner and verifier before validation download/parsing. Data: author-maintained FewRel 1.0 repository pinned at commit `278a2315d2138810a379cd8d5718914dc56e2582`, CC BY-SA 4.0. Validation SHA-256 `76bb44c2485b6faed358a3ce040eadafcc8a8835245cd7e6afc1bef672d4a0bf`, Git blob SHA-1 `fe103ba5f52de1f0c070d66c7a8ba9de20c9f96c`, 3,534,147 bytes. Train SHA-256 `8e9e58a05d559be773cbe18a8d4a16ba17e6d397663f9f05a056f894a94b92c1`, Git blob SHA-1 `4fee283724b455bab1fcbf76bfdef02283bb44f5`, 14,298,985 bytes. The train/validation relation-key intersection is empty (64 vs 16 classes). No sentence payloads are included in this archive.

Model: `sentence-transformers/all-MiniLM-L6-v2`, immutable revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`; quantized ONNX CPU AVX2 artifact and tokenizer hashes were checked against the R18 model manifest. Environment: AMD EPYC 9V74, Linux 6.18.64, Python 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0, ONNX Runtime 1.32.0, tokenizers 0.23.3, float32 vectors, batch size 32, one thread. Reported container logical CPUs: 5. CPU frequency and energy were not measured.

## Reproduction

Use the immutable source URLs and exact commands in [`experiments/r30_fewrel_validation_hdc/README.md`](../../experiments/r30_fewrel_validation_hdc/README.md), with the R24 hash-locked dependency set. Raw outputs are `validation_predictions.json` and `independent_audit.json`. The independent verifier re-embeds inputs and independently reconstructs episodes, projections, model fits, predictions, bootstrap intervals, and decisions; status `PASS_R30_INDEPENDENT_REPLAY`. [`analysis.json`](analysis.json) is a post-run descriptive summary and has no decision effect. All archived output/code hashes are listed in [`SHA256SUMS`](SHA256SUMS).

## Checksums

- Runner SHA-256: `a3d4c7986d10c5c497d67fb9dc0f122e492fc2ccb273e6515e492705b80058d3`
- Independent verifier SHA-256: `5140ae529987f0321cce39e8e35bdd21650014eb25ead99c29dc8d8486e8df38`
- Supplementary analyzer SHA-256: `f31fd131f41d53f601a2ede573baf91522dcc28920d7109fc6ff24d74ec165d6`
- Source manifest SHA-256: `d6531b36a69bf96af3ce74796c2b03a635300eec56c29e2dda00be97ad99d9db`
- Raw prediction archive SHA-256: `d15fee1ae6b39ebf664cbe3174821752aa9cc45cf8984c68f395ae4426e0bc32`
- Independent audit SHA-256: `7ead24f8f0f5ed2d9bce45d1639b03ee9a8ece60657bb095307bfdad69fab12f`
- Descriptive analysis SHA-256: `7610d512a98d0ce187ae0f4335c7090b7cca5ca9a3cbaa35ac1bb2658e41836a`

Overall research goal remains **ACTIVE**. Next, preserve these validation classes from further selection and prioritize a new attention-free representation-transfer experiment on fresh data; do not retune R30 on this public validation.
