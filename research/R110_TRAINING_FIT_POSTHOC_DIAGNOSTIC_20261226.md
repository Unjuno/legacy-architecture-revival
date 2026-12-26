# R110 post-hoc training-fit diagnostic

Status: **EXPLORATORY / DEVELOPMENT-ONLY / AFTER GATE FAILURE**. This diagnostic was specified after the fixed R110 development gate returned false and before any R110 test file was generated. It did not change the gate, models, or protocol.

## H/T/D/C/U

- **H:** If the saved direct MLP fits its training-family structures but fails on the one-self-loop development family, the observed failure is consistent with topology-family transfer difficulty in this synthetic setup rather than a simple inability to fit the training rows.
- **T:** Load the three frozen R110 checkpoints and run the registered 4,096 train rows through the fixed direct decoder. Compare canonical/minimal structure validity, observed membership fit, exact structure match, and product-DFA language equivalence. No model fit, threshold selection, data mutation, test access, or candidate reranking is performed.
- **D:** Descriptive resubstitution counts only. It is not a confirmation criterion and no CI or generalization estimate is attached. Replaying the analyzer must reproduce its JSON byte-for-byte.
- **C:** Training resubstitution is optimistic; exact target structures are present in training; the topology family is deliberately shifted in development; both could contribute. Low training loss does not isolate the objective/representation mechanism.
- **U:** One synthetic grammar and three saved seeds on the same 4,096 training tasks. No inference to other DFA sizes, grammars, languages, or historical systems.

## Results

For seeds 17/23/41, direct outputs matched the exact training target on 4,078/4,096, 4,084/4,096, and 4,087/4,096 rows. Grammar-valid outputs were 4,093/4,096, 4,093/4,096, and 4,094/4,096; observed memberships fit on 4,083, 4,085, and 4,088 rows. The held-out one-self-loop development family had 0/512 functional-equivalent direct outputs per seed and only 1, 1, and 3 observed-fit outputs.

This contrast is compatible with a severe family-shift/generalization failure. All three fits also reached the fixed 80-iteration cap and emitted `ConvergenceWarning`, so further optimization remains a competing explanation. The diagnostic does not prove topology shift is the sole cause or that the architecture cannot generalize under different training coverage or outputs.

## Reproduction

```bash
python scripts/analyze_r110_training_fit.py \
  --train-dev results/r110_family_generalization_20261226_attempt001/data/train_dev.json \
  --dev-results results/r110_family_generalization_20261226_attempt001/dev/dev_results.json \
  --out /tmp/r110_training_fit_replay.json
```

The first replay was byte-identical to the saved analysis. No test data exist in this attempt.
