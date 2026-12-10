# R101 teacher depth-adequacy pilot 002 — pre-data attempt 005

Status: **DATA-FREE MECHANICS AND CPU PREFLIGHT PASS; TASK DATA NOT GENERATED.** This is a mechanics/profile record only. No registered graph rows, candidates, labels, model fits, predictions, or benchmark scores were created. No H1/H2/H3 result or efficiency claim follows.

## Registered scope and decision

Pilot 002 and Amendments 001–002 define ten supported `(head, shortest-proof-depth)` strata, 20 balanced query slots per graph, an explicit query-head embedding, 64 four-bit rule-table probe vectors, 46-edge graphs, and a four CPU-hour cap for nine fits. The attempt-005 smoke created only deterministic in-memory fixtures for code mechanics and a short model microprofile; it did not write or retain those fixtures.

**H:** data-free witness/probe construction conforms to the frozen schemas and a query-head-conditioned teacher can execute the registered tensor interface without attention.

**T:** three program seeds; verify all ten witness components and shortest depths; verify every one of 64 ordered relation pairs for each program (192 probe graphs total) against a separate fixed-point closure implementation; profile three optimizer/evaluation steps over a synthetic in-memory batch sized to 8 graphs × 20 queries.

**D:** schema gate passes only if all component depths, 46-edge counts, 64 four-bit table predictions per program, and model tensor dimensions pass. Budget gate passes only if the worst-case 9 × 60 epoch projection is at most 14,400 process-CPU seconds.

**C:** data-free fixture success does not show that a learned model can learn the behavior from examples. A short microprofile may differ from full-run throughput, and the projected cap leaves no H1/H2/H3 or serving-efficiency evidence.

**U:** same-repository implementation and audit, synthetic generated fixtures, no independent external review yet; task-data generation, labels, training, confirmation, language inputs and deployment costs are outside this record.

## Outcome

The mechanics gate **PASS** across program seeds 404, 505 and 606, each with all 10 planted strata and 64/64 probe pairs checked. The independent oracle found exact planted shortest depths and the expected four-head rule-table vector for all 192 probe cases. The model has 175,505 parameters. With 160 queries per microbatch, mean profile costs were 0.13652 CPU seconds for one optimizer step and 0.02885 CPU seconds for one evaluation forward. The conservative max-epoch projection is 8,929.79 CPU seconds, below the registered 14,400-second cap. Environment: Python 3.12.14, PyTorch 2.6.0+cpu, NumPy 2.3.5, Linux x86_64, 5 visible CPUs, cgroup quota 4.0 CPU, one PyTorch intra/inter-op thread; peak RSS 336,284 KiB.

Decision: **PASS_DATA_FREE_SCHEMA_AND_BUDGET**. This permits completion of the remaining pilot-002 implementation and independent source review; it does not authorize graph-row generation by itself.

## Preserved implementation failures

The initial implementation smoke stopped before task data existed:

1. A direct script invocation did not include the repository root on `PYTHONPATH`; it stopped at package import. Rerunning with `PYTHONPATH=.` resolved this launch issue.
2. The first witness builder reused node slices incorrectly when a base edge was prepended to the recursively derived prior path. The data-free shortest-depth check caught the node collision; the recursive node slice was corrected.
3. The first probe audit mistakenly counted 37 filler nodes rather than 37 filler nodes plus 3 probe nodes. The independent audit expected 40 witness/probe nodes and 24 distractor nodes; the count was corrected.

These failures and their fixes are retained here rather than discarded. None consumed task rows, labels or fitted checkpoints.

## Reproduction

From repository root:

```bash
PYTHONPATH=. python scripts/smoke_r101_teacher_pilot002.py \
  --report results/r101_teacher_depth_pilot_20261207_attempt005_predata/mechanics_and_profile.json
```

The JSON report stores exact seeds, environment, per-program checks and profile values. The next required work is a data-free independent source review and implementation of the input-only label path, independent full target/depth auditor, trainer, scorer and raw-output replay before any task data are generated. Pilot 002 still requires a clean frozen commit before registered rows. Confirmation is prohibited in this pilot.
