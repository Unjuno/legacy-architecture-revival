# R12 relation-span pooling — validation candidate failed

**Status: `VALIDATION_CANDIDATE_FAIL`; no test generated.** Contextual relation-span pooling improves the fixed-executor validation result by 25.87 pp over first-token ([CLS]) pooling, but reaches only 81.83%, below the preregistered 85% candidate gate. O is 100%. Independent model/output verification passes with zero errors. Confirmatory H1 is **NOT_RUN**; H2 **NOT_RUN**; H3 **NOT_TESTED**.

## H/T/D/C/U

- **H:** On identical generated facts, head labels, training rows, encoder and BFS executor, mean pooling over contextual token states between entity mentions improves held-out-template path accuracy over [CLS] pooling by ≥10 pp, with positive story-cluster CI and absolute C≥0.95 on confirmatory data.
- **T:** 200 fresh train stories (seed `2026120410`, 18,270 relation rows) and 400 validation stories (seed `2026120411`, 3,998 relation rows, 12,266 queries/story split total) using a 12-name vocabulary and new templates. Three head seeds `{17,23,41}`. R10/R11 records were excluded.
- **D:** Candidate gate requires SPAN≥0.85 and O=1.0 before test generation. SPAN=0.8183; O=1.0. Gate fails by 3.17 pp, so test generation is prohibited. H1 confirmatory remains NOT_RUN. The validation CI does not replace the test criterion.
- **C:** Synthetic grid trees with short explicit direction sentences, controlled entity mentions, and finite held-out templates. DistilBERT pretraining overlap cannot be established. Subject/object spans are supplied/controlled; this is not open-domain extraction.
- **U:** One encoder revision, three head seeds, one CPU float32 backend, finite grammar. No natural-text result, energy or complete inference measurement; H2/H3 and historical cause are untested.

## Validation-only results

| Route | Exact path accuracy | Correct / total |
|---|---:|---:|
| A canonical-only parser | 0.00% | 0 / 36,798 |
| B first-token ([CLS]) pooling | 55.96% | 20,594 / 36,798 |
| C contextual relation-span mean | 81.83% | 30,113 / 36,798 |
| O gold edges | 100.00% | 36,798 / 36,798 |

The registered 10,000-resample story-cluster interval for C−B is +25.87 pp (95% CI +22.50 to +29.07 pp), conditional on the three fitted seeds. Per-seed B is 52.98%, 56.17%, 58.74%; C is 82.77%, 81.70%, 81.03%. All six heads achieve 100% internal story holdout relation accuracy. This supports the pooling hypothesis on these validation templates, while absolute task accuracy fails the fixed adequacy gate. Do not tune these templates or treat the positive effect size as a confirmatory H1 result.

An explicitly exploratory validation-only template breakdown shows that the held-out family P2 accounts for most SPAN route errors: SPAN relation accuracy is 44.42% and path accuracy 27.79% on P2, while P1/P3/P4 path accuracy is 100%. The frozen P2 wording is “The X is on the {direction}-adjacent cell from Y,” which may be less idiomatic than the other forms. This is a protocol/template-quality limitation, not grounds to remove P2 or change the 85% gate after evaluation. Future protocols should have independent language review before freezing templates and use fresh splits.

Independent verification re-encodes all 3,998 validation facts with the pinned model, checks all 23,988 saved relation predictions, and independently recomputes 147,192 A/B/C/O query rows with zero errors. O and the separate mechanics audit are 100%/PASS. The R12 test file was neither generated nor accessed.

## Cost and reproduction

Pinned DistilBERT revision: `12040accade4e8a0f71eabdb258fecc2e7e948be`; CPU float32, one thread. Offline train feature extraction: 308.39 s; validation feature extraction: 64.97 s; fit time: ~1.9–3.7 s/head. Whole-process peak RSS: 2,528,496 KiB. No route latency, model-size, peak route RSS, energy, or end-to-end runtime comparison was measured; these numbers are offline work only.

```bash
/tmp/legacy-r9-venv/bin/python experiments/path_cue_h1/r12_feasibility.py \
  --run results/r12_feasibility_20261204_r1 \
  --registered-commit 62faeaf2a5b138ed22cff930795b002240fa9a51
/tmp/legacy-r9-venv/bin/python scripts/verify_r12_feasibility.py \
  --run results/r12_feasibility_20261204_r1
/tmp/legacy-r9-venv/bin/python scripts/analyze_r12_validation.py \
  --run results/r12_feasibility_20261204_r1
sha256sum -c results/r12_feasibility_20261204_r1/SHA256SUMS
```

Runner outputs are covered by `SHA256SUMS`; verifier, analysis, report and attempts are covered by `ANALYSIS_SHA256SUMS`. Preserve this result. A future pooling or relation-representation study requires a new preregistration and fresh validation data; do not adjust the 85% gate here.
