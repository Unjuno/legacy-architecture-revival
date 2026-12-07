# R101 teacher depth-adequacy pilot 002 — pre-data attempt 007

Status: **DATA-FREE MECHANICS AND CPU PREFLIGHT PASS; TASK DATA NOT GENERATED.** This is an in-memory schema/probe/profile run. No registered graph rows, labels, fits, predictions, or benchmark outcomes were created.

## Hypothesis, check, gate

**H:** The registered ten-stratum graph and 64-pair/four-head probe mechanics can be constructed and independently audited for all three frozen programs; the query-head-conditioned attention-free teacher fits the registered tensor interface; projected nine-fit CPU use stays under the four-hour cap.

**T:** Run data-free graph/witness checks for seeds 404, 505, 606; independently recompute shortest depths; construct and audit all 64 relation pairs per program against the full closure; run a short optimizer/evaluation microprofile at 8 graphs × 20 queries.

**D:** Require all strata and 192 probes to pass, plus projected CPU use ≤14,400 seconds.

**C:** In-memory mechanics do not show that a teacher can learn from generated labels. A short CPU profile may not match a full run. No speed advantage, H1/H2/H3 result, or historical cause is tested.

**U:** Same-workspace implementation and independently coded audit, synthetic fixed-schema fixtures only; no task data, text, external reviewer, confirmation set, or deployment path.

## Result

Mechanics **PASS**: all 10 planted strata passed exact shortest-depth checks for three programs. All 64 ordered relation pairs per program (192 cases) returned the expected four-head rule vector under the separate fixed-point audit. Each graph and probe had 64 nodes and 46 unique edges. The model has 175,505 parameters. Three-step mean CPU microprofile: 0.13039 s/optimizer step and 0.03050 s/development forward with 160 queries per batch. The registered max-epoch projection is 9,530.88 CPU seconds, under the 14,400-second cap.

Environment: Python 3.12.14, PyTorch 2.6.0+cpu, NumPy 2.3.5, Linux x86_64; 5 visible CPUs, cgroup limit 4 CPUs, one intra/inter-op thread; peak RSS 331,132 KiB. The exact machine-readable report is [mechanics_and_profile.json](mechanics_and_profile.json).

**Decision: PASS_DATA_FREE_SCHEMA_AND_BUDGET.** This passes only the mechanics/profile gate. A clean source freeze and independent source review remain required before registered rows may be generated. No task-data label, model adequacy, or execution-efficiency conclusion follows.

## Reproduction

```bash
PYTHONPATH=. python scripts/smoke_r101_teacher_pilot002.py \
  --report results/r101_teacher_depth_pilot_20261207_attempt007_predata/mechanics_and_profile.json
```

See the frozen task definition and prospective clarifications in [protocol](../../../research/R101_TEACHER_DEPTH_PILOT_002_PREREGISTRATION.md) and [Amendments 001–005](../../../research/).
