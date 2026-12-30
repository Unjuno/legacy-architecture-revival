# R101 teacher depth-adequacy pilot 002 — pre-data attempt 012

Status: **DATA-FREE MECHANICS AND FULL-PATH CPU PREFLIGHT PASS; TASK DATA NOT GENERATED.** This in-memory run wrote no task rows, labels, checkpoints, prediction data, or benchmark results.

**H:** all ten registered witness strata and exact relation-table probes are structurally valid under an independent path/closure audit; optimized collation preserves the 19-feature input; and full collation plus training/evaluation fits within the four-hour CPU cap.

**T:** for program seeds 404/505/606, independently reconstruct each witness's rule-ordered directed path, match metadata rule tables to the program, verify shortest depths, and check all 64 pair probes per program. Compare optimized and naive collator tensors bit-for-bit and profile three optimizer/evaluation iterations with collation timed inside each step.

**D:** all 192 probe cases and tensor checks pass; query-head embedding gradients are finite; projected maximum workload ≤14,400 CPU seconds.

**C:** in-memory mechanics/profile checks do not test whether a teacher can learn the task, and do not establish H1/H2/H3 or a serving-speed claim.

**U:** synthetic fixtures and same-workspace code, with a separate audit implementation but no external source review or registered task data.

## Outcome

The independent audit passed all ten path structures for three programs, and all 192 probe vectors matched. Optimized and reference collators produced bit-identical node features, edge indices, query indices, and query-head IDs. The query-head embedding received finite gradients. Each fixture used 64 nodes and 46 edges; the model has 175,505 parameters.

Collate-inclusive profile: 0.14589 CPU seconds per optimizer/backward step and 0.03330 seconds per development forward. Projected 9-fit maximum: **9,676.17 CPU seconds**, under the 14,400-second cap.

Environment: Python 3.12.14; PyTorch 2.6.0+cpu; NumPy 2.3.5; Linux x86_64; 5 visible CPUs, 4-CPU cgroup quota, one intra/inter-op thread, peak RSS 345,060 KiB. The JSON report records hashes and source state: [mechanics_and_profile.json](mechanics_and_profile.json).

**Decision: PASS_DATA_FREE_SCHEMA_AND_BUDGET.** Source freeze and independent source review still gate data generation.

```bash
PYTHONPATH=. python scripts/smoke_r101_teacher_pilot002.py \
  --report results/r101_teacher_depth_pilot_20261207_attempt012_predata/mechanics_and_profile.json
```
