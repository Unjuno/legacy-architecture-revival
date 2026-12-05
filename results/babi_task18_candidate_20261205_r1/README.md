# R26 bAbI Task 18 train-only candidate audit

Status: **r2 train mechanics PASS; H3 NOT_RUN; test unopened.** This is candidate triage, not an architecture comparison.

## Data and profile

Only `tasks_1-20_v1-2/en-10k/qa18_size-reasoning_train.txt` was used. The licensed source archive is SHA-256 `0364ebde659f14d11bc21744516c5ec49d3d06cb692733f66680771244998898` (Facebook, Inc., bAbI tasks v1.2, CC BY 3.0). The member SHA-256 is `9e7c15107067d2070170ef12579a8bfe34dfc35a7ac9ebd13f2001dc1a7488f9`. It contains 1,978 worlds, 12,445 fact lines, and 10,000 yes/no queries (4,972 yes; 5,028 no) with two annotated support lines per query. Surface facts are 6,224 `fits inside` and 6,221 `bigger than`.

## r2 train-only semantic audit

The frozen [r2 runner](../../experiments/r26_babi_task18/audit_train_v2.py) builds a directed size-order edge per fact, updates the graph only when each fact line arrives, and tests transitive reachability at the query's position. It scores **10,000/10,000** answers correctly and all **10,000/10,000** annotated supports orient consistently with the answer (for a `no`, support lines form the reverse size path). The independent implementation uses incremental transitive closure rather than the runner's reachability traversal and matches every row: **PASS_R26_PREFIX_AWARE_TRAIN_REPLAY**. See [`train_only.json`](train_only.json) and [`independent_audit.json`](independent_audit.json).

This is a mechanics/oracle check only. It has no timing, memory, learned baseline, held-out evaluation, H1/H2/H3 decision or historical-causation claim.

## Preserved r1 failure and source/data limit

The earlier r1 attempt is preserved as [`attempt_r1_full_world_two_hop.json`](attempt_r1_full_world_two_hop.json). Its parser accumulated every fact in a world before scoring earlier questions and treated only a shortest path of exactly two edges as `yes`; that output reached 84.62%. The initial independent audit rejected its saved predictions, exposing future-fact leakage. r2 fixed query-prefix visibility and followed the released data's transitive labels.

The pinned Facebook generator source [`Size.lua`](https://github.com/facebook/bAbI-tasks/blob/ccd8fd6af76d35346109e7bb5f7de9138d055e01/lua/babi/tasks/Size.lua) sets `steps=2`, while the released train member includes a positive query with a direct relation in its available prefix and a two-fact support. The exact shortest-path semantics of that source version therefore do not match a naive reading of the released records. R26 is scoped to the released train/test QA task and its prefix-aware transitive size-order labels; it is not a reproduction of that generator routine.

The official Task 18 test has not been accessed, hashed, parsed, or evaluated. The separate [R26 H3/adequacy preregistration](../../research/R26_BABI_TASK18_H3_PLAN.md) is now frozen with a story-disjoint 80/10/10 R-GCN fitting, early-stop and score design. It still prohibits test access until the frozen train-only R-GCN adequacy run passes independently and a separate matched-path test runner/resource harness is committed. Do not reuse R25's invalid child `ru_maxrss` values. Full candidate analysis is in [R26 audit](../../research/R26_BABI_TASK18_CANDIDATE_AUDIT.md); the complete version history is in [`AUDIT_HISTORY.md`](AUDIT_HISTORY.md).
