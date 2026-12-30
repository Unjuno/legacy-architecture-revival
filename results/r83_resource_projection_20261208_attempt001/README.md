# R83 resource projection preflight attempt 001

Date: 2026-12-08. Result: **`UNCERTAIN_NOT_AUTHORIZED`**. This is a transparent, incomplete projection, not a budget pass. No corpus split was generated, no readout was fit, and no benchmark was evaluated.

## Scope and measured case

The reproducible probe (`scripts/r83_budget_probe.py`) creates one deterministic 18-premise / 10-query development-shaped theory in memory, checks query labels against the independent Floyd–Warshall core, runs parser A, then loads the pinned local BGE model and measures feature extraction plus postprocessing with a fake constant head. The fake head exists solely to include route plumbing; it is not trained or scored. The probe does not write a split or call the guarded generator/trainer/evaluator runners.

Run from repository root:

```bash
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=2 PYTHONPATH=. python scripts/r83_budget_probe.py > results/r83_resource_projection_20261208_attempt001/probe.json
```

Observed on Python 3.12.14, CPU-only PyTorch 2.6.0, Transformers 4.46.3, scikit-learn 1.8.0, 5 visible CPUs (affinity 0–4), Torch threads 2. The exact 29-package R83 lock check passes. One-theory timings varied between two exploratory calls: generation 0.00065–0.00333 CPU s, independent oracle core 0.00072–0.00075 s, A route 0.00014–0.00015 s, and B feature plus fake-head route 0.377–0.739 CPU s. Attempt 001 records one replay; these tiny samples are noisy and are not stable throughput estimates. Model load was about 0.68 CPU s. Process peak RSS was 486,904 KiB (0.464 GiB) with model loading included.

## Count-scaled known-stage subtotal

`projection.json` applies the latest probe values linearly to 1,400 theory generations, 1,400 oracle-core calls, 14,400 fit feature rows, 600 development/confirmation theories, five B evaluation heads per theory (the current evaluator recomputes B features per head), and one model load. The resulting illustrative subtotal is about 1,437 CPU seconds. It is not conservative: the one-case batch is small, repeated SAGA reads/optimizes the feature matrix, and it omits several required stages. The fit feature matrix alone is exactly 63.3 MiB (`14,400 × 1,152 × 4` bytes), excluding copies and optimizer/model state.

Unmeasured stages include the five frozen SAGA fits (up to 3,000 iterations each), full split verifier passes and cross-split audits, 10,000-replicate bootstrap analyses, complete serialization/hash/package work, and full-path peak RSS during fitting/evaluation. The observed 0.464 GiB is a lower observation, not a full-run upper bound. No defensible uncertainty margin can be assigned to the omitted training cost from current evidence, so the 17,280 CPU-second / 9.6-GiB authorization thresholds cannot yet be tested. The 21,600 CPU-second / 12-GiB hard stops remain unchanged.

## H / T / D / C / U

- **H:** Current one-theory evidence is enough to identify whether any known stage obviously exceeds the fixed total cap.
- **T:** Profile one complete shaped theory and linearly expose the registered counts, while listing every required unmeasured stage.
- **D:** No known-stage subtotal alone exceeds the cap, but required training/audit/bootstrap and full-run RSS remain unbounded from evidence. Therefore `UNCERTAIN_NOT_AUTHORIZED`, not PASS.
- **C:** Linear scaling of a one-case CPU smoke can understate full batches, cache effects, convergence iterations, verification overhead, and memory copies; a fake head does not model SAGA fit or trained-head predict cost.
- **U:** No uncertainty-margined total projection, model-quality result, energy result, or H1/H2/H3 result. This probe does not authorize the forbidden generation/fitting/scoring stages.

## Next permitted decision

First obtain the exact-hash independent semantic/protocol review and maintainer identity/conflict verification. Then decide through an additive protocol amendment, reviewed before use, whether to permit a strictly synthetic shape-only SAGA timing/RSS probe (no task IDs, text records, real labels, or quality scoring). If not permitted, keep the R83 compute gate unresolved; do not infer a pass from the subtotal. Overall research objective remains ACTIVE / NOT COMPLETE.
