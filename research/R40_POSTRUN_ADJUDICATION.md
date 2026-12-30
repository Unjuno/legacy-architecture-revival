# R40 post-run status correction

Recorded 2026-12-06. R40 was frozen before validation access in commit `7193367`; its metadata-only split digest and code/dependency hashes are in `experiments/babi_task03_h1_h2_h3/freeze_manifest.json`. The H1/H2/H3 validation screen is archived at `results/r40_babi_task03_h1_h2_h3_20261205_r1/README.md` and independently replayed.

The plan's original status text was not updated after the freeze and execution. Its final “manifest absent / no model evaluated” paragraph is stale. Correct status:

- H1: FAIL for this task/protocol because lexical A and spaCy B both scored 100%; no representation lift is observable.
- H2: NOT_RUN because the all-worker spaCy resource instrumentation contaminated isolated worker measurements.
- H3: NOT_RUN because the compact direct-answer MLP scored 24–28%, below the preregistered 95% validation adequacy gate.
- Independent output audit: PASS. Official test: remains closed.
- The validation set is viewed and closed to model selection. No rerun, threshold change, or test confirmation follows from this correction.

The frozen plan and manifest are preserved unchanged so their archived source hashes remain verifiable. This document corrects project status only; it does not amend the R40 experiment or turn a NOT_RUN into a result. Follow-up requires a fresh protocol and evaluation data.
