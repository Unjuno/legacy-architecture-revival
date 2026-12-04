# bAbI tree adequacy r1 — failed implementation attempt

Status: **NOT_RUN / IMPLEMENTATION_ERROR**. The train-only runner extracted only the pinned training member and successfully saved ten decision-tree fold models, then stopped at candidate summary collection with `KeyError: 'candidate'`. No OOF prediction ledger, accuracy, comparator-adequacy decision, validation access or test access was produced. Do not interpret these model artifacts as result evidence.

The partial model files are preserved under `models/`; their hashes are in `ATTEMPT_SHA256SUMS`. This failure is documented in the preregistered [plan](../../research/R3_BABI_TASK19_TREE_ADEQUACY_PLAN.md). The corrected run will use a new output directory r2; this attempt is immutable.
