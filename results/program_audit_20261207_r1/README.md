# Cross-cycle reproducibility audit — 2026-12-07

Status: **AUDIT PASS for archived R102 integrity and stored audit outcomes; full oracle rerun NOT COMPLETED within the session budget.** This is a verification of existing artifacts, not new model-performance evidence.

## R102 FAUSTUS path-GNN attempt 001

- Archived decision remains `NOT_RUN_CONFIRMATION / DEV_SCREEN_FAIL`; confirmation scoring is prohibited by the preregistered development gate and was not run.
- K=8: macro-cell micro-F1 0.548100, exact accepted-set accuracy 0.000125. K=16: 0.568353 and 0.000250. Both miss the preregistered 0.99/0.99 development gate.
- Training took 5,709.06 CPU seconds for five seeds. This is an offline fitting cost, not inference speed evidence.
- Stored pre-label input audit and full target audit each report 240 graphs, zero errors, independent regex-position BFS. Stored decision records `independent_data_verification: PASS_ZERO_ERRORS` and `confirm_targets_read_by_training: false`.
- The archive `SHA256SUMS` manifest was independently checked against **738/738 files**, all passing.

The overall verifier was invoked twice during this audit: one full target replay and one `--inputs-only` replay. Both traversals were interrupted because the independent regex-position BFS/hash scan did not finish in the available command window. The stored audit JSON and whole-archive SHA-256 manifest remain intact; these interruptions are recorded as `NOT_COMPLETED`, not as a fresh PASS. Do not use the attempt's unopened confirmation labels for follow-up selection.

## R101 pilot 002 pre-data attempt 016

The clean-head smoke report remains `PASS_DATA_FREE_SCHEMA_AND_BUDGET`: all 192 registered probes pass; no task rows, labels, or fits were generated. Production-labeler parity passed across nine sequential in-memory fixtures. Projected full-path CPU is 12,211.18 s against 14,400 s, with 15.2% estimated headroom; four archived profile projections range from 9,638.76 to 12,211.18 s. This is feasibility evidence with modest margin, not a timing guarantee. Source commit in the archived report is `eb8f61753e28e43e7408829db357b9589dcb0512`, with `working_tree_dirty: false`.

## Reproduction commands

From repository root:

```bash
sha256sum -c results/faustus_r102_h3_20261207_r1/SHA256SUMS
python scripts/verify_faustus_r102.py results/faustus_r102_h3_20261207_r1/data --inputs-only
python scripts/verify_faustus_r102.py results/faustus_r102_h3_20261207_r1/data
PYTHONPATH=. python scripts/test_r101_teacher_pilot002_label_rng.py
```

The two R102 verifier commands are resource-intensive on this host. This archive records the interrupted reruns so they are not misrepresented as completed verification.

## Hypothesis status

This audit changes none of the scientific decisions: R102 is a frozen candidate-screen failure with confirmation `NOT_RUN`; R101 pilot 002 remains pre-data pending independent exact-source review; H1/H2/H3 overall remain unresolved; the overall research goal remains **ACTIVE**.
