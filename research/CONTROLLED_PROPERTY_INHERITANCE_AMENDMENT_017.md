# Controlled property-inheritance Amendment 017: H3 runner mechanics and replay field alignment

Registered 2026-12-08 before any registered data generation, model execution, or task scoring. This records implementation constraints and a mechanics finding; it changes no H3 estimator, sample, threshold, training recipe, or decision rule.

## H / T / D / C / U

- **H:** The first executable H3 slice can train the frozen scale-specific MLP, score it beside marker passing on the same graph/query worlds, and produce complete route/Q-cell timing records that pass independent replay. Confirmation execution must fail closed without the exact development manifest, passing authorization, and development-fitted heads.
- **T:** Run `scripts/run_controlled_property_h3.py` on two temporary generator-built worlds (one per graph scale) with one train/development seed. Check output coverage using the committed prediction, timing, and extraction replay tools. Separately attempt confirmation with no authorization/manifest. No registered data are read or written.
- **D:** The temporary smoke returns `PASS_MECHANICS_ONLY`: 204 prediction rows, 12 paired timing groups, both G heads serialized, and all independent replays pass. Confirmation without gate files exits nonzero before fitting/scoring.
- **C:** A two-world smoke cannot show that the runner matches full five-seed inventories, model adequacy, H3 quality, complete resource budget, or the final bundle/manifest contract.
- **U:** The H3 runner is a first route slice only; routes A/B/C/D and integration into a full schema-v2 bundle remain unfinished. No registered experiment or H1/H2/H3 result exists.

## Replay schema correction

The generated annotations call the ordered support list `proof_fact_ids`. The prediction replay verifier had instead read `support_fact_ids`; the earlier hand-written fixture repeated that wrong field and did not catch it. The verifier and fixture now use the generator's `proof_fact_ids` field. The generated-world H3 smoke independently replays successfully after the correction. This repairs an implementation-contract mismatch before registered data access; it does not alter labels or score outcomes.

