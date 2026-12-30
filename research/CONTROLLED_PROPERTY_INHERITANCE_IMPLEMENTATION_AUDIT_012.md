# Controlled Property Inheritance Implementation Audit 012

Date: 2026-12-08  
Scope: first H3 runner slice and generated-world replay contract; temporary synthetic mechanics only.

## H3 runner slice

`scripts/run_controlled_property_h3.py` now implements structured graph/query routes E (marker passing) and G (the preregistered scale-specific MLP). It trains one G head per seed and graph scale from train worlds, saves weights as safetensors, scores both routes on identical query subsets, and emits paired route/Q-cell timings with an exact component-sum check. Registered mode checks the frozen five-seed, per-scale world counts. Confirmation mode requires the passing development authorization and manifest, independently verifies that manifest, checks the exact fit-world hash and recipe, and loads the development-fitted G heads instead of refitting.

The temporary generated-world smoke covers one seed and one world at each graph size. Its E/G outputs contain 204 prediction rows and 12 timing groups; independent answer, timing, and extraction replays all pass. A confirmation attempt without authorization is refused. The result is `PASS_MECHANICS_ONLY`; generated temporary labels and predictions are not evidence for H3.

## Replay field mismatch found

While replaying actual generator-built smoke worlds, the prediction verifier rejected all worlds because it expected `support_fact_ids`, while the generator emits `proof_fact_ids`. The old hand-authored fixture shared the verifier's mistaken key. Both the verifier and fixture now use the generator field, and the same generated-world smoke passes. No registered worlds had been created, so this was fixed before study use. See [Amendment 017](CONTROLLED_PROPERTY_INHERITANCE_AMENDMENT_017.md).

## Remaining gaps

This is not the integrated runner. A/B/C/D and F are not implemented in it; no direct teacher or extraction output is generated, and it does not yet produce the complete manifest/statistics/gate bundle. The H3 runner's temporary output therefore cannot be a claim-bearing registered bundle. Next: extend the frozen runner interface with H1 BIO cache/head and A parser, then pinned T5 C/D; integrate extraction replay, statistics, manifest, source audit and development gate. Before any registered data, run a full temporary schema-v2 bundle smoke and measure actual CPU/RSS against the existing budget.

