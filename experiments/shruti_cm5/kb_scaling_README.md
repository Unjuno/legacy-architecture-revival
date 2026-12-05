# SHRUTI-inspired KB scaling diagnostic

This single-host experiment is defined in [`research/R3_SHRUTI_KB_SCALING_PLAN.md`](../../research/R3_SHRUTI_KB_SCALING_PLAN.md). It compares indexed backward search, unindexed full-rule scanning, and bottom-up closure over fixed target queries while adding synthetic distractors. It is not a CM-5 replication or full SHRUTI/H3 result.

Run only from the frozen clean source commit recorded in the plan:

```bash
python experiments/shruti_cm5/kb_scaling.py --run results/shruti_kb_scaling_YYYYMMDD_r2 1124943bf3d7aa8185f50f6c40f257847d71d7f5
```

Python standard library only. The run writes `theories.json`, reloads/parses that exact file before inference, and saves separate generation, write, read/parse, closure, factset, rule-index, query, and estimated per-method route costs. It also saves every explicit prediction/query/repetition, index serialization bytes, environment and checksums.

Afterward, verify and analyze with `python scripts/verify_shruti_kb_scaling.py --run results/shruti_kb_scaling_20261204_r2` and `python scripts/analyze_shruti_kb_scaling.py --run results/shruti_kb_scaling_20261204_r2`.
