# R13 relation extraction feasibility runner

This frozen H1 feasibility screen consumes only the committed R13 generated train and validation worlds. It has no test/split selector beyond train and validation, and never loads any official StepGame dataset payload.

The contextual candidate uses the immutable Apache-2.0 checkpoint distilbert/distilbert-base-uncased at revision 12040accade4e8a0f71eabdb258fecc2e7e948be. The encoder is frozen on CPU. For each edge sentence the runner reconstructs the source template with [unused0] before every target placeholder and [unused1] before every reference placeholder. It mean-pools hidden states at those marker tokens, concatenates the [CLS] state, stores float16 features, then fits a scikit-learn multiclass logistic head on float32 conversions of those saved features. Each of three heads trains on a 90% story-grouped subset and reports the disjoint 10% internal holdout. There is no encoder fine-tuning.

The deterministic A baseline uses the fixed cue vocabulary and subject-orientation rules in research/R13_STEPGAME_H1_PLAN.md; it contains no template IDs or full sentence rules. Both A and B receive the known target/reference pair from the generated mechanics metadata and use the same path executor. This is relation extraction into a fixed symbolic mechanism, not full entity detection or an efficiency comparison.

Use the pinned environment in requirements.txt (the existing .venv-r7 matches it in the current workspace):

    .venv-r7/bin/python experiments/r13_stepgame_relation/run_feasibility.py --train results/r13_generated_mechanics_20261204_r1/train --validation results/r13_generated_mechanics_20261204_r1/validation --output results/r13_feasibility_20261204_r1/attempt2
    .venv-r7/bin/python scripts/verify_r13_model_outputs.py --run results/r13_feasibility_20261204_r1/attempt2 --train results/r13_generated_mechanics_20261204_r1/train --validation results/r13_generated_mechanics_20261204_r1/validation

The runner refuses to overwrite an output directory and writes an attempt record before feature extraction. The independent verifier reconstructs the lexical output, recomputes head predictions from saved features and coefficients, checks internal story-group splits, rebuilds graph routes, and recomputes all validation scores. A later test coordinator may be added in a separate commit only if the frozen validation gate passes. A feasibility PASS is not confirmatory H1 evidence and does not test H2 or H3.
