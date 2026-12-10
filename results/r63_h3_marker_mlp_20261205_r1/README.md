# R63 H3 marker passing versus small MLP

Status: **CONFIRMATION DATA PASS; MODEL SCORING NOT YET RUN.** H3 was preregistered in `research/R63_H3_MARKER_MLP_PREREGISTRATION.md` before the confirmation corpus was written. The confirmation generator and independent verifier are checked in at `experiments/r63_text_to_graph/generate_h3_confirmation_v1.py` and `scripts/verify_r63_h3_confirmation_v1.py`.

- 4,800 fresh clusters, seed 6310, SHA-256 `2b069172fdf041d753719eddd134c29588fe5211a317d56cf4c4515063b3ad2d`.
- 100 rows in each of 24 rule schemas × 2 path orientations; four reserved template lineages 12–15; 4,800 TRUE / 4,800 UNKNOWN query labels.
- Independent verifier recomputed labels from observed facts and rules and checked all text renderings and template IDs: **PASS, zero errors**. No train or H1-development entity IDs overlap.
- No model has been fit and no confirmation prediction has been produced. The next step is implementation fixture checks, then run the fixed train-only MLP adequacy gate. If the gate passes, score the confirmation once; if it fails, preserve `H3=NOT_RUN` without changing settings.

The H1 result remains independently verified H1 FAIL; it is a separate claim. H3 uses only structured graph inputs and cannot establish language extraction quality or historical causation. Overall goal remains ACTIVE.

## Runner preparation

The preregistered runner and independent result verifier are implemented at `experiments/r63_text_to_graph/run_h3_marker_mlp_v1.py` and `scripts/verify_r63_h3_marker_mlp_v1.py`. Before model fitting, implementation mechanics checks passed on 100 train-only graph rows: marker propagation reproduced every stored answer and the graph/query encoding had the registered 828 features. These checks did not train a model or read confirmation outcomes. The independent confirmation data audit was strengthened to verify the schema-ID mapping and exactly 14 unique entities per graph; it still passes with zero errors.

## H3 run 001 outcome

The frozen MLP comparator failed its train-held-out adequacy gate at 48.500% mean query accuracy (per-seed 48.229%, 49.167%, 48.104%); the registered floor was 95% mean and 90% for every seed. Therefore H3 is NOT_RUN, not a mechanism FAIL. No confirmation predictions or serving timings exist. The independent replay verifies the gate values and NOT_RUN disposition with zero errors. See run_001/README.md. The runner had materialized confirmation features and labels in memory before the gate but did not train on them or use them to score; this confirmation set is retired for any future H3 candidate. Train-only diagnosis shows 100% fit accuracy but 48.2–49.2% held-out accuracy, consistent with severe graph-row overfitting. The next step is a separately preregistered graph-structured comparator development on train-only data; any later confirmation must use a fresh seed because the original H3 confirmation has been retired.
