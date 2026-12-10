# R101 teacher depth-adequacy pilot 002 — pre-data attempt 010

Status: **FULL-PATH DATA-FREE MECHANICS AND CPU PREFLIGHT PASS; TASK DATA NOT GENERATED.** This run used in-memory schema fixtures only. No task rows, labels, model fits, development predictions, or benchmark scores were produced.

**H:** registered witness/probe mechanics pass all checks for all three programs and full training/evaluation batch construction remains within the 14,400 process-CPU-second cap.

**T:** independent closure checks over all ten strata and all 64 pair probes per program; three optimizer/evaluation steps, rebuilding collation during each timed step, over an 8-graph × 20-query batch.

**D:** PASS if all 192 probe cases and schema checks pass and the extrapolated maximum nine-fit work is ≤14,400 CPU seconds.

**C:** A short profile may differ from the full run. It does not establish teacher adequacy, H1/H2/H3, serving efficiency, or historical causes.

**U:** synthetic in-memory fixtures; separate closure audit but no external source reviewer or task data.

## Outcome

All ten strata passed for program seeds 404, 505, and 606. All 192 probe graphs (64 per program) matched expected four-head outputs under independent closure; every fixture had 64 nodes and 46 edges. The query-head embedding received finite gradients. The model has 175,505 parameters.

The profile timed feature collation together with model computation: 0.14143 CPU seconds per optimizer/backward step and 0.03593 CPU seconds per development forward for 160 queries. The maximum registered workload projects to **9,577.18 CPU seconds**, below the four-hour cap.

Environment: Python 3.12.14, PyTorch 2.6.0+cpu, NumPy 2.3.5, Linux x86_64, 5 visible CPUs, cgroup quota 4 CPUs, one PyTorch intra/inter-op thread, peak RSS 331,976 KiB. The report includes source commit, dirty state and SHA-256 hashes: [mechanics_and_profile.json](mechanics_and_profile.json).

**Decision: PASS_DATA_FREE_SCHEMA_AND_BUDGET.** Earlier attempts 005–009 excluded collation and remain preserved as exploratory estimates only; Amendment 007 defines this full-path profile as the budget check. Source freeze and independent source review still gate registered data generation.

Reproduce:

```bash
PYTHONPATH=. python scripts/smoke_r101_teacher_pilot002.py \
  --report results/r101_teacher_depth_pilot_20261207_attempt010_predata/mechanics_and_profile.json
```
