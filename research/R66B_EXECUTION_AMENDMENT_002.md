# R66b execution amendment 002 — student memory worker import path

Date: 2026-12-06. The first N=1024 RSS command completed teacher seed 41, then stopped before producing student seed 41 because the student branch could not import `experiments.r65_neural_to_rule.runtime`. One JSONL row was written. That partial diagnostic is preserved at `results/r66b_r65_transfer_scale_20261206_r1/memory/attempt_001/`; it will not be mixed with the final set.

## Correction

Add the repository root to `sys.path` before entering either memory route. This affects only the student's import resolution; the fixed student rules, teacher checkpoint, data, RSS definition, and decision criteria are unchanged. Since RSS is a descriptive, non-gating diagnostic, no accuracy or timing result is affected. Rerun all six isolated processes with the corrected source into a fresh `memory/measurements.jsonl` so every route/seed has the same profiler hash.

- Audited score/data commits remain unchanged: `3883cee`.
- Corrected profiler SHA256: `7f395c51d6dfe31256606b8fdfa98c1542d9785d5117b0a070535203ce55e3ea`.
- No student RSS value was written in the failed attempt; no score artifact was changed.

Commit and push this diagnostic-only correction before rerunning the memory collection.
