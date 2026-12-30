# R101 teacher depth-adequacy pilot 002 — pre-data attempt 009

Status: **DATA-FREE MECHANICS AND CPU PREFLIGHT PASS; TASK DATA NOT GENERATED.** This run made only in-memory fixtures and performed a brief profile. It wrote a mechanics/profile report, not task rows, labels, checkpoints, predictions, or benchmark outcomes.

**H:** the ten registered proof-depth strata and exact 64-pair/four-head probes can be constructed and independently audited for all three programs, and the max-epoch model fit/development workload fits within 14,400 CPU seconds.

**T:** data-free generation and independent closure audit for all three programs; all 64 relation pairs per program; three optimizer/eval profile steps using 8 graphs and 160 queries.

**D:** all 192 probe cases and schema checks pass, and the worst-case projection stays under the registered cap.

**C:** schema mechanics do not establish learning adequacy. A short microprofile is an estimate and does not establish serving efficiency or architecture superiority.

**U:** same workspace, synthetic in-memory fixtures, separate implementation of closure checks; no independent external source reviewer or registered task data.

## Outcome

Mechanics **PASS** across 3 programs × 10 strata and 192 exact-table probe cases. The independent audit matched witness depths and all expected four-head outputs; every graph had 64 nodes and 46 edges. Model parameter count is 175,505. At 160 queries/batch, measured means were 0.14900 CPU seconds per optimizer/backward step and 0.03029 CPU seconds per evaluation forward. The max-epoch projection for nine fits plus development passes is **9,681.20 CPU seconds**, below the 14,400-second cap.

Environment: Python 3.12.14, PyTorch 2.6.0+cpu, NumPy 2.3.5, Linux x86_64, 5 visible CPUs, cgroup quota 4 CPUs, one intra/inter-op thread, peak RSS 346,844 KiB. The report records the source commit, dirty-tree flag, and SHA-256 hashes for the mechanics/model/auditor/smoke files: [mechanics_and_profile.json](mechanics_and_profile.json).

**Decision: PASS_DATA_FREE_SCHEMA_AND_BUDGET.** The registered task split remains unopened. Source freeze and independent source review must still pass before data generation. The complete input/label/trainer/scorer/replay implementation is present, but it has not been run on task data.

Reproduce with:

```bash
PYTHONPATH=. python scripts/smoke_r101_teacher_pilot002.py \
  --report results/r101_teacher_depth_pilot_20261207_attempt009_predata/mechanics_and_profile.json
```
