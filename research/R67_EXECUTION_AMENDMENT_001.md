# R67 execution amendment 001 — mechanics fixture gradient expectation

Date: 2026-12-06. The first train-only implementation fixture aborted on an overstrict test assertion: it required every relation-specific model parameter to receive a gradient even when the tiny fixture graph contained no edges for those relations. R65's frozen model intentionally skips transforms for absent relations, so those parameters can have `grad=None`. No R67 data were generated and no teacher was fit. Preserve the attempt and original empty stdout under `results/r67_multi_program_20261206_r1/attempt_001/`.

The fixture assertion is narrowed to require a finite forward result, at least one gradient, and finite values for every gradient that exists. This does not change the model, generator, task, training, extraction, evaluation or decision gates. Freeze the test correction before retrying the fixture; successful output uses a new filename.
