# H3 runner smoke mechanics

Date: 2026-12-08

The H3-only runner trained two temporary scale-specific G heads from one generated train world per scale, then evaluated routes E/G on one temporary development world per scale. It produced 204 prediction rows and 12 timing groups; independent prediction, timing, and extraction replay passed. A separate attempt to score confirmation without a development manifest and passing authorization was rejected.

This is `PASS_MECHANICS_ONLY`. It has one seed and one world per scale, so it is not the registered study, a quality estimate, an H3 result, or evidence of speed advantage. No registered examples or model outputs were accessed. The run also exposed and fixed the `proof_fact_ids`/`support_fact_ids` verifier mismatch documented in [Audit 012](../../../research/CONTROLLED_PROPERTY_INHERITANCE_IMPLEMENTATION_AUDIT_012.md).

Reproduce with `python scripts/mechanics_controlled_property_h3_runner.py`. The command creates all worlds and model artifacts inside a temporary directory, then deletes them. The archived JSON contains only mechanics checks and command outcomes, not fixture data or model weights.
