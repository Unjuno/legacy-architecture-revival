# R101 teacher depth-adequacy pilot 002 — pre-data attempt 008

Status: **DATA-FREE MECHANICS AND CPU PREFLIGHT PASS; TASK DATA NOT GENERATED.** This run used only in-memory schema fixtures and a short microprofile. It produced zero registered graph rows, labels, fitted models, predictions, or benchmark metrics.

## Registered checks

**H:** Ten-stratum witness graphs and 64 ordered relation-pair probes can be generated and independently checked for all three seeded programs; the query-head-conditioned attention-free teacher has a viable forward/backward path; maximum registered fit/development work remains within 14,400 CPU seconds.

**T:** For seeds 404/505/606, check all ten witness shortest depths and all 64 table pairs per program against a separately coded closure audit; profile three optimizer/evaluation steps using a synthetic in-memory 8-graph/160-query batch.

**D:** PASS requires all 192 probe cases and schema checks to pass plus projected CPU ≤14,400 seconds.

**C:** This does not measure learning adequacy, H1/H2/H3, serving speed, or historical causes. Short-run timing has environmental variance.

**U:** Same-workspace implementation and separate audit implementation; synthetic mechanics only; no independent external review or registered data.

## Result

Mechanics PASS for three programs, all ten strata, and all 192 probe cases. The independent closure audit matched witness depths and the expected four-head output for every pair. Each fixture had 64 nodes/46 edges. The model has 175,505 parameters; at 160 queries/batch, measured step means were 0.15621 CPU seconds for optimizer/backward and 0.03574 seconds for a development forward. The max-epoch projection is 10,365.25 CPU seconds, below the four-hour cap.

Environment: Python 3.12.14, PyTorch 2.6.0+cpu, NumPy 2.3.5, Linux x86_64; 5 visible CPUs, cgroup limit 4 CPUs, one PyTorch intra/inter-op thread; peak RSS 339,512 KiB. The report includes source commit, dirty-tree state, and code SHA-256 values: [mechanics_and_profile.json](mechanics_and_profile.json).

**Decision: PASS_DATA_FREE_SCHEMA_AND_BUDGET.** This is the mechanics/profile gate only. Registered data remain prohibited until all source is committed/frozen and the independent source review is documented.

## Reproduction

```bash
PYTHONPATH=. python scripts/smoke_r101_teacher_pilot002.py \
  --report results/r101_teacher_depth_pilot_20261207_attempt008_predata/mechanics_and_profile.json
```

The bootstrap estimand is clarified prospectively in [Amendment 006](../../../research/R101_TEACHER_DEPTH_PILOT_002_AMENDMENT_006.md), which supersedes Amendment 004's mistaken all-queries-correct cluster indicator.
