# R13 StepGame-style relation-extraction feasibility

Status: **validation candidate FAIL; confirmatory H1 NOT_RUN; H2/H3 NOT_TESTED.** This report covers only project-generated train/validation data. No official StepGame examples or reserved-test worlds were accessed or generated.

## Frozen question and decision

R13 asked whether frozen contextual DistilBERT features plus a linear relation head could beat a fixed lexical cue baseline when both fed the same fixed spatial graph/vector/path executor, on held-out template IDs. The validation gate required B >= 0.85 for every seed and on average, A <= 0.90, O=1.0, and a zero-mismatch independent audit. This was a candidate feasibility screen, not confirmatory H1. H2 transfer to a compact runtime and H3 comparison with a lightweight neural executor were not tested.

## Validation results

| Route | Accuracy | Details |
|---|---:|---|
| A lexical cue parser | 0.776 | 776/1,000 end-to-end story answers; 224 abstentions |
| B DistilBERT features + logistic head, seed 17 | 0.327 | 327/1,000 |
| B, seed 23 | 0.325 | 325/1,000 |
| B, seed 41 | 0.325 | 325/1,000 |
| B mean | 0.3257 | Seed range 0.325–0.327 |
| O gold relation edges | 1.000 | 1,000/1,000 |

At edge level, A accuracy and coverage were both 0.9163. B relation accuracy was 0.4050–0.4067. The independent verifier reports zero relation-output or story-path-output mismatches and verifies four pinned checkpoint files. The candidate gate **FAILS**; consequently no test data were generated. The result does not measure H1 on a confirmatory test, H2, H3, energy, or complete-path efficiency.

The model features were `[CLS]`, mean target-marker state, and mean reference-marker state (2,304 concatenated dimensions). DistilBERT was frozen at `distilbert/distilbert-base-uncased` revision `12040accade4e8a0f71eabdb258fecc2e7e948be`; markers reused existing vocabulary IDs, adding zero embedding rows. The classifier was scikit-learn multinomial logistic regression, C=1, lbfgs, max_iter=500, on saved float16 features converted to float32. Split data, per-edge predictions, story predictions, internal train holdout predictions, feature arrays, heads, exact model digests and metadata are included in `attempt2/`.

## Attempts and warnings

Attempt 001 is preserved at [`ATTEMPT_001.md`](ATTEMPT_001.md): preprocessing failed before feature extraction because the fast tokenizer split the marker strings. It yielded no predictions or score. The fix registered those existing tokens as special tokens without resizing the model embeddings.

Attempt 002 completed and was independently audited. All three logistic fits reached their configured `max_iter=500`; scikit-learn emitted convergence warnings. The process also emitted SciPy/sklearn `OptimizeWarning: Unknown solver options: iprint`. The console warning stream was observed, but was not captured as a raw log; this reporting gap is retained rather than reconstructed. Heads and predictions are saved and were independently recomputed, but lack of convergence is a material optimization limitation. Train grouped holdout relation accuracy was 0.9974–0.9994 while held-out-template validation relation accuracy was about 0.406; this pattern is consistent with poor template transfer, but does not isolate its cause from optimization, feature/head choice, or generator properties.

## Cost and environment

CPU float32 inference/features; batch size 32; four PyTorch threads; maximum encoded length 30. Python 3.12.14, PyTorch 2.6.0+cpu, Transformers 4.46.3, NumPy 2.5.5, scikit-learn 1.6.1. The recorded process wall time was 280.91 s, CPU time 757.85 s, peak RSS 1,316,664 KiB. Model/tokenizer loading took 0.58 s, train feature extraction 142.86 s, validation extraction 34.76 s, and head fitting 32.45–32.95 s per seed. These are feasibility-run measurements, not an A/B efficiency comparison: no matched hardware/backend complete-path timing or compact runtime was evaluated. Offline extraction/training cost is reported separately from any serving claim.

## Integrity, provenance, and interpretation

Run manifest and all raw output files are checksummed in [`sha256sums.txt`](sha256sums.txt). The independent audit is `attempt2/independent_audit.json`. The source plan and candidate audit record the StepGame source commit, model revision, data generation and frozen gates. The generated task uses a finite source-derived template set, controlled entity pairs and clean chains; it is not an official StepGame benchmark score.

This screen rejects this specific DistilBERT marker-feature/logistic-head candidate under the frozen validation gate. Because the optimization did not converge, B's poor result cannot establish that modern representations are unsuitable, that relation extraction is intrinsically difficult, or that the fixed classical executor is limited. O=100% only validates the fixed executor against gold relations for this generated geometry. No historical failure cause has been established. Keep the viewed validation set closed to tuning and choose a distinct research candidate.
