# bAbI Task 19 tree/forest comparator adequacy

This is a train-only, story-grouped five-fold OOF screen under [`research/R3_BABI_TASK19_TREE_ADEQUACY_PLAN.md`](../../research/R3_BABI_TASK19_TREE_ADEQUACY_PLAN.md). It extracts only the pinned training member and never opens official validation or test members. Candidate models are depth-limited/unlimited decision trees, 64-tree ExtraTrees with at most 64 leaves per tree, and a matching RandomForest over sparse parsed fact/query features. It is not confirmatory H3. Fold predictions and metrics are checkpointed as soon as each fold finishes so interruption does not erase completed OOF evidence.

After freezing the runner and verifier on a clean commit, reproduce with:

```bash
python experiments/babi_task19/tree_adequacy.py \
  --run results/babi_task19_tree_adequacy_YYYYMMDD_r1 FROZEN_SHA
python scripts/verify_babi_tree_adequacy.py \
  --run results/babi_task19_tree_adequacy_YYYYMMDD_r1
```

The archive contains all OOF predictions, fold models, story-group IDs, fit/inference times, cluster-bootstrap intervals, source hashes, environment and a SHA-256 manifest.
