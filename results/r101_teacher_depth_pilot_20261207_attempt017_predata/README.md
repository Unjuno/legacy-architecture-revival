# R101 teacher depth-adequacy pilot 002 — pre-data attempt 017

Status: **CLEAN-HEAD DATA-FREE MECHANICS PASS; FOUR-HOUR PREFLIGHT PASS; INDEPENDENT SOURCE REVIEW STILL REQUIRED.** No task rows, labels, fits, predictions, or scores were generated.

## H / T / D / C / U

- **H:** Current clean source head passes registered data-free mechanics and production-labeler parity checks, and the full-path nine-fit CPU projection is within the fixed 14,400-second budget.
- **T:** Run the data-free smoke across all 192 registered probes and three sequential graph draws per registered program seed, then run the production `label_graph` parity checker against an independent label-stream reconstruction on nine in-memory fixtures.
- **D:** Mechanics and parity checks pass; projected CPU is at most 14,400 seconds; working tree is clean; no rows or labels are written.
- **C:** A microbenchmark projection is not nine actual fits and reflects one host/backend. It does not test teacher adequacy, H1/H2/H3, semantic quality, or historical cause.
- **U:** CPU speed varied in archived runs; operating conditions and clock state may alter runtime. The exact-source independent review has not passed, so no generation is authorized.

## Outcome

`PASS_DATA_FREE_SCHEMA_AND_BUDGET`. All 192 probes passed. The projected nine-fit workload took **9,149.84 CPU seconds** against the 14,400-second cap. The 175,505-parameter model's train/dev microprofile steps were 0.13748/0.03197 CPU seconds; peak RSS was 342,084 KiB. The data-free labeler parity script passed on nine sequential fixtures. Environment: Python 3.12.14, PyTorch 2.6.0+cpu, NumPy 2.3.5, Linux x86_64, four-CPU cgroup quota.

Source head recorded by the runner: `10c7d6a1d999aea33a49295484cad7381e1e993e`; `working_tree_dirty: false`. Frozen implementation hashes match the previous smoke records. This is a new feasibility observation only; it does not invalidate or replace earlier profiles.

Five preserved full-path projections now span **9,149.84–12,211.18 seconds**, a 33.5% range relative to the minimum. The highest projection still leaves 15.2% headroom below the cap. Treat the interval as a noisy exploratory budget estimate, not a timing guarantee or benchmark.

## Reproduction

```bash
PYTHONPATH=. python scripts/smoke_r101_teacher_pilot002.py \
  --report /tmp/r101_teacher_pilot002_attempt017.json
PYTHONPATH=. python scripts/test_r101_teacher_pilot002_label_rng.py
```

The archived [mechanics/profile JSON](mechanics_and_profile.json) and [label parity output](label_rng_smoke.log) preserve the run. Input and label generation remain prohibited until independent review passes against the exact frozen source head.
