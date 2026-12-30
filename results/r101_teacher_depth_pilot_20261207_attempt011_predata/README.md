# R101 teacher depth-adequacy pilot 002 — pre-data attempt 011

Status: **DATA-FREE MECHANICS AND FULL-PATH CPU PREFLIGHT PASS; TASK DATA NOT GENERATED.** This run used only in-memory fixtures and wrote no task rows, labels, trained models, predictions, or benchmark scores.

**H:** the ten registered witness strata and all relation-pair/head probes pass independent mechanics checks; the optimized batch collator is equivalent to the independent reference; and full collate+train/eval computation fits the four-hour CPU cap.

**T:** check all 10 witness depths and 64 probes per program across seeds 404/505/606; compare every collated tensor bit-for-bit against a deliberately unoptimized reference on 8 graphs × 20 queries; confirm finite gradients reach the query-head embedding; profile 3 optimizer and 3 evaluation steps with collation inside each timed step.

**D:** all 192 probe pairs, all tensor equality checks, and gradient checks pass; projected nine-fit max-epoch CPU time ≤14,400 seconds.

**C:** this is synthetic data-free code mechanics, not learning adequacy, H1/H2/H3, serving efficiency, or evidence about historical failure causes. A short profile remains an estimate.

**U:** same workspace with a separate closure and tensor-reference implementation; no external source reviewer or registered data.

## Results

All ten proof-depth strata passed for each of the three programs. The independent closure audit matched all 192 four-head probe vectors. Each graph had 64 nodes and 46 edges. Optimized and independent collators produced bit-for-bit equal node features, edge arrays, query indices, and head IDs; the four-row head embedding received finite gradients. Model size: 175,505 parameters.

The full-path profile included collating features within each timed step: 0.14943 CPU seconds per optimizer/backward step, 0.03219 seconds per development forward. Projected maximum for nine fits plus development passes: **9,807.08 CPU seconds**, below 14,400 seconds.

Environment: Python 3.12.14, PyTorch 2.6.0+cpu, NumPy 2.3.5, Linux x86_64, 5 visible CPUs, cgroup quota 4 CPUs, one intra/inter-op thread, peak RSS 342,336 KiB. The report stores source state and hashes: [mechanics_and_profile.json](mechanics_and_profile.json).

**Decision: PASS_DATA_FREE_SCHEMA_AND_BUDGET.** This passes the mechanics and profile gates only. Source freeze and independent source review remain required before task-data generation.

```bash
PYTHONPATH=. python scripts/smoke_r101_teacher_pilot002.py \
  --report results/r101_teacher_depth_pilot_20261207_attempt011_predata/mechanics_and_profile.json
```
