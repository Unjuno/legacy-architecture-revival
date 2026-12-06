# R72a preflight source amendment 001

Recorded 2026-12-06 after the first Aug-only invocation failed on its first payload file and before retry. Original plan and failed output remain unchanged.

## Failure and evidence

The registered profiler requested the pinned `data/LogicBench(Aug)/first_order_logic/bidirectional_dilemma/data_instances.json` blob at commit `c014153303c98de4d5f09d41c3a235cd869be5c8`. Git object identity matched (235,312 bytes; Git blob SHA-1 `da1da02a2a19e330c7184e04f19e601536c05d5f`; SHA-256 `5d685fc98ffee9a52b4f2171ce2da3f30c036ef80f14ef96dd20731f4972886f`). The parser then exited because the author artifact names its top-level list `data_samples`; the author README's example describes this field as `samples`. No aggregate profile or prediction was produced. The full fetched file is preserved in `results/r72_logicbench_aug_preflight_20261206_r1/source/`; no Eval/HF payload was requested.

## Bounded correction

Update only the profiler and independent verifier to read `data_samples`, which is the field name observed in the first permitted Aug artifact. Keep the same fixed source commit, 25-file Aug-only scope, byte integrity requirements, 50-sample/100-query per-family gate, and all other criteria. Do not add the Eval paths, train a model, or score any prediction. The retry uses a new output archive (`r2`) and preserves the failed `r1` invocation.

This is a schema-name portability correction, not a gate or hypothesis change. If a later Aug file reveals another structure, preserve that run and issue a separate explicit amendment before any further retry. The overall research goal remains ACTIVE.
