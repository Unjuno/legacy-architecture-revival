# R82 order-invariant parser mechanics — attempt 002

Status: **CLEAN_COMMIT_REPLAY_PASS; exploratory mechanics only.** Replayed the exact verifier from source commit `da2ff908f713a133105dbc78488b2e070b5431cc` with a clean worktree. Attempt001's exploratory/dirty-worktree classification remains intact.

The verifier again matched the independent canonical renderer for 32 valid orderings and rejected all 8 malformed controls. No task data, models, prior R82 output, or answers were accessed. This does not estimate old-split repair or change R82 attempt002's `FAIL_ADEQUACY`.

Reproduce from repository root:

```bash
python experiments/r82_typed_ir/verify_order_invariant_mechanics.py
```

Command, environment, stdout/stderr and source hashes are archived here. H1 follow-up remains NOT_RUN.
