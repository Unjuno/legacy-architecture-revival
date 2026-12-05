# R63 H3 marker passing versus small MLP

Status: **CONFIRMATION DATA PASS; MODEL SCORING NOT YET RUN.** H3 was preregistered in `research/R63_H3_MARKER_MLP_PREREGISTRATION.md` before the confirmation corpus was written. The confirmation generator and independent verifier are checked in at `experiments/r63_text_to_graph/generate_h3_confirmation_v1.py` and `scripts/verify_r63_h3_confirmation_v1.py`.

- 4,800 fresh clusters, seed 6310, SHA-256 `2b069172fdf041d753719eddd134c29588fe5211a317d56cf4c4515063b3ad2d`.
- 100 rows in each of 24 rule schemas × 2 path orientations; four reserved template lineages 12–15; 4,800 TRUE / 4,800 UNKNOWN query labels.
- Independent verifier recomputed labels from observed facts and rules and checked all text renderings and template IDs: **PASS, zero errors**. No train or H1-development entity IDs overlap.
- No model has been fit and no confirmation prediction has been produced. The next step is implementation fixture checks, then run the fixed train-only MLP adequacy gate. If the gate passes, score the confirmation once; if it fails, preserve `H3=NOT_RUN` without changing settings.

The H1 result remains independently verified H1 FAIL; it is a separate claim. H3 uses only structured graph inputs and cannot establish language extraction quality or historical causation. Overall goal remains ACTIVE.
