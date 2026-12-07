# R102 FAUSTUS path-recognition H3 — attempt 001

Status: **`NOT_RUN_CONFIRMATION / DEV_SCREEN_FAIL`**. The preregistered development adequacy gate failed, so the held-out confirmation scoring and timing were not run. This is a failed candidate screen for the frozen compact GNN, not evidence that all learned executors are limited, not an H3 confirmatory FAIL, and not evidence about FAUSTUS language acquisition or the historical causes of earlier systems' performance.

## Frozen comparison

The target is complete Table-2 path recognition for Elaboration, Ref, Filler, View, and Constraint on fresh synthetic typed graphs with 40 supplied marker origins. The exact path-free nine-state DFA executor M0 produces the target; an independent regex-position BFS audits it. The candidate is an attention-free recurrent relational GNN with width 16, per-relation transforms, a GRU update, and depths K=8/16. The gold target includes full `D*` closure. Dev qualification requires micro-F1 and exact accepted-set accuracy both ≥0.99, averaged across the five model seeds and four in-distribution cells.

## Gate result

| Dev depth | Macro-cell micro-F1 | Macro-cell exact set accuracy | Median full-route latency | Qualifies |
|---|---:|---:|---:|---|
| K=8 | 0.548100 | 0.000125 (0.0125%) | 96.709 ms | No |
| K=16 | 0.568353 | 0.000250 (0.0250%) | 184.696 ms | No |

Both depths missed the 0.99 gate by a wide margin. K=16 improved micro-F1 slightly but remained near zero on exact per-marker sets and was slower on development. Because no candidate qualified, the protocol prohibits confirmation. There are **no confirmatory quality, latency, throughput, RSS, or H3 outcome estimates** for this attempt. Do not use development latency as a speed claim.

M0's target mechanism was independently verified against the separate regex-position BFS across all 240 generated graphs. The input-only pre-label audit passed (240/240, zero errors), then M0 labels were generated (240) and the full independent target audit passed (240/240, zero errors). Fit and development use disjoint graph-seed clusters from confirmation. The trainer read only fit and development splits; confirmation labels were not read by training or dev selection.

## Compute and artifacts

- Frozen code commit: `93195f87838c9c828c9130b2d4e72f79856663ec`.
- Freeze manifest: `code_freeze.json` (23 source/protocol files).
- Environment: Python 3.12.14, PyTorch 2.6.0+cpu, Linux x86_64 on AMD EPYC 9V74, CPU only, intra/inter-op threads 1/1 (cgroup CPU quota 4 cores).
- Inputs: 80 fit, 40 development, 120 confirmation graphs. Targets and audit metadata: 240 each. Graph payloads contain only nodes, edges, and origins; planted properties and witness paths are audit sidecars.
- Input generation: 3.14 s. M0 target generation after the required pre-label PASS: 38.51 s. Five-seed training plus development selection: 5,709.06 s (95.15 min); seed training time totals are in `models/development_screen.json`.
- Candidate: 3,781 parameters per seed; checkpoint files are 20,756 bytes each. These are development artifacts, not a deployable model decision.
- `models/development_screen.json` preserves all epoch histories, fit losses, per-seed dev metrics, thresholds, dev timings, selected-depth decision, environment, and checkpoint hashes.
- `data/` preserves all generated inputs, targets, audit sidecars, manifests, pre-label audit, full independent verification, label-generation report, and the code-freeze manifest. `SHA256SUMS` covers this attempt archive.

## Interpretation and next action

This screen demonstrates that the registered GNN training recipe did not recover the exact marker closure to the required level on development. It does not isolate whether the limitation is finite depth, architecture, optimization, sparse labels, task regularity, or another training choice; no post-hoc tuning is performed on this development set. H1, H2, and historical-cause claims remain `NOT_RUN` / `NOT_ESTABLISHED`.

Preserve attempt 001 unchanged. Before a fresh attempt, inspect saved per-property errors and path-length/depth strata as descriptive diagnostics, formulate a specific falsifiable training-capacity hypothesis, and preregister any revised model or training rule with new fit/development/confirmation seeds. Do not reopen confirmation data from this attempt for selection.

Protocol and rationale: [`research/R102_PREREGISTRATION_001.md`](../../research/R102_PREREGISTRATION_001.md), [`research/R102_FAUSTUS_PATH_GNN_H3_DESIGN_DRAFT.md`](../../research/R102_FAUSTUS_PATH_GNN_H3_DESIGN_DRAFT.md).
