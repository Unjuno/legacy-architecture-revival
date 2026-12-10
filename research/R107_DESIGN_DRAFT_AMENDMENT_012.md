# R107 design draft amendment 012: relation/direction density diagnostic

Status: **data-free diagnostic; no graph records, labels, models, or registered data generated.** This extends Amendments 010–011 by decomposing the fixed witness streams into relation labels and forward/inverse traversal channels.

## H / T / D / C / U

- **H:** The density parity rule does not materially skew planned relation/direction path composition beyond stochastic D* length draws.
- **T:** Replay the ten ordered witness path instances for all 1,500 candidate IDs; count each `(relation, forward/inverse)` traversal by assigned density. Do not call `generate_record` or build full graph records.
- **D:** All fixed non-D* traversal counts match exactly across densities: I-forward 7,500; S-forward 3,750; S-inverse 750; C-forward 3,000; C-inverse 750; F-inverse 750; V-forward 750. Only D-forward varies: sparse 11,214 (14.952 per graph) vs dense 11,187 (14.916), a total difference of 27 among 750 slots per density. Total traversal counts are 28,464 vs 28,437. This is descriptive; no equivalence margin or hypothesis test was preregistered.
- **C:** Matching planted path traversals does not guarantee matching accepted-collision labels after noise, graph connectivity, path ambiguity, or learning difficulty. Inverse traversals are a fixed handful of source-specific cases and do not validate relation semantics.
- **U:** Deterministic finite candidate streams, no external review, and no evaluation data or outcomes. No claim of statistical equivalence or absence of confounding.

This narrows density allocation concerns to D* draws and downstream graph/noise interaction. Independent review remains necessary before preregistration or any registered generation. See [result](../results/r107_density_relation_direction_mechanics_20261208_r1/README.md) and [runner](../scripts/check_r107_density_relation_direction.py). Overall objective **ACTIVE / NOT COMPLETE**.
