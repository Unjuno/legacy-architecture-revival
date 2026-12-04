# SHRUTI-inspired KB scaling diagnostic

This single-host experiment is defined in [`research/R3_SHRUTI_KB_SCALING_PLAN.md`](../../research/R3_SHRUTI_KB_SCALING_PLAN.md). It compares indexed backward search, unindexed full-rule scanning, and bottom-up closure over fixed target queries while adding synthetic distractors. It is not a CM-5 replication or full SHRUTI/H3 result.

Run only from the frozen clean source commit recorded in the plan:

```bash
python experiments/shruti_cm5/kb_scaling.py --run results/shruti_kb_scaling_YYYYMMDD_r1 FROZEN_SHA
```

Python standard library only. The run saves theories, every per-query/repetition result, operation counts, setup/query timing summaries, environment and checksums.
