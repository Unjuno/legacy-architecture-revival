# R32 corrected train-only H1 fit (R2)

## Status

**Independent replay PASS; H1 train-only OOF signal is weak and not a performance claim.** The R2 run compares lexical HDC (A) with MiniLM-feature HDC (B) on the same fixed HDC executor. It uses all ordered entity pairs, including self-pairs, in the FIRE oracle-entity-pair task. It does not evaluate entity detection.

The 5-fold sentence-grouped OOF micro-F1 is 0.95% for A and 3.33% for B, a +2.38 percentage-point difference. At the frozen threshold both methods overpredict labels heavily (1,242,342 A and 237,626 B predictions against 5,928 positive targets), and exact-set accuracy is 0% for A and 35.77% for B. This train-only result indicates a representation signal for H1, but the absolute scores make it inadequate as a useful relation extractor.

The first R2 process completed embedding, fitting, and serialization of all model and OOF arrays, then exited with a `TypeError` in the final JSON summary expression (`micro_f1` called without targets). The archived JSON was reconstructed from the saved arrays and train payload. The independent verifier recomputed the full encoder representation and all fitted quantities and passed. Runtime, per-stage timing, and peak RSS were not saved by the failed process and are not reported. The exact runner source is retained in `runner_at_run.py`; the exception is retained in `fit_failure.txt`.

## Independent audit

The verifier rebuilt 69,019 ordered pairs from 2,117 pinned train rows and matched all source IDs, targets, sentence groups, A/B prototypes, OOF scores, thresholds, predictions, and metrics. It opened neither dev nor test. See `independent_audit.json`.

## Reproduction

See [experiment instructions](../../../experiments/r32_fire/README.md) for the exact commands and pinned environment. Training and verifier source hashes are recorded in `train_result.json` and `independent_audit.json`. The compressed model archive retains prototypes, projection, thresholds, OOF scores, and predictions. No source sentence text is archived.

## Scope and limits

This is H1 only. The separately frozen one-time H1 test is in [R2 test report](../fire_multilabel_hdc_test_20261205_r2/README.md). H2 and H3 were not run in R2. A positive B−A result does not imply the 1 pp accuracy/2× speed objectives, attention-free transfer success, classical mechanism superiority, or historical failure causation. The overall research goal remains active.
