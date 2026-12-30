# R63 H3 MLP adequacy-gate failure diagnostic

Registered after run 001's NOT_RUN_INADEQUATE_MLP outcome and before examining any additional MLP outputs. Confirmation correctness remains unopened; the run-001 runner created no confirmation predictions or timing.

## Question

Did the frozen one-hidden-layer MLP miss the registered gate because it failed to fit its training partition, because it generalized poorly to the held-out train graphs, or because its predictions/labels are degenerate?

## H, T, D, C, U

- **H:** training accuracy on the 80% fit partition will distinguish optimization/feature failure from held-out generalization failure.
- **T:** replay the three already fitted gate models on their exact train-fit and 20% held-out rows; report class balance, predicted class balance, confusion counts, accuracy by seed and schema×orientation cell, and nonzero feature counts. Use saved run-001 gate weights only.
- **D:** if fit accuracy is also near chance, classify as fit/representation inadequacy for this fixed MLP; if fit accuracy is high while gate accuracy is near chance, classify as train-held-out generalization failure; if predicted class or label counts are inconsistent, classify as an implementation/label issue requiring audit. No threshold tuning or model refit.
- **C:** the vector feature mapping or MLPClassifier output convention could be wrong even if the stored gate metrics replay.
- **U:** same train-derived split already served as the registered adequacy gate; these are descriptive diagnostics, not fresh generalization evidence and not a valid comparator score. No confirmation examples or labels may enter this analysis.

This diagnostic cannot change run 001's NOT_RUN status or justify scoring its confirmation set. Any new MLP configuration requires a separate preregistration and fresh untouched confirmation data.


## Result

The diagnostic found 100% fit accuracy for each seed, but held-out accuracies of 48.23%, 49.17%, and 48.10%. The held-out split is balanced at 2,400 TRUE and 2,400 UNKNOWN; each model predicts roughly half positive. Across its 48 schema × orientation cells, seed 11 accuracy ranges from 35% to 61%. The fixed MLP therefore memorized the training rows but did not generalize to fresh generated graph rows. This supports a representation/inductive-bias explanation for this comparator only; it is not an H3 result, does not compare the classical mechanism, and does not establish a general neural or historical limitation. Confirmation remains retired and unscored. See the raw [diagnostic](../results/r63_h3_marker_mlp_20261205_r1/run_001/gate_failure_diagnostic.json).
