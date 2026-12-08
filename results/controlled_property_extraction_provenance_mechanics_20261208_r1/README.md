# Raw extraction provenance mechanics

Date: 2026-12-08

This follow-up closes a schema-v2 gap found after Audit 010: raw triple extraction output and its independent replay were not hash-bound in run bundles. Amendment 016 adds mandatory `extractions` and `extraction_replay` artifacts, binds their inputs, binds the replay hash into statistics, and adds the extraction verifier to the required source inventory.

The archived result contains temporary synthetic bundle fixtures only. A valid bundle passes and a raw extraction mutation, even after refreshing the manifest's own file hash, is rejected by the independent replay hash. This is `PASS_MECHANICS_ONLY`; no model output or registered data were generated.

Reproduce with `python scripts/mechanics_controlled_property_run_manifest.py`. Full rationale and boundaries are in [Amendment 016](../../../research/CONTROLLED_PROPERTY_INHERITANCE_AMENDMENT_016.md) and [Audit 011](../../../research/CONTROLLED_PROPERTY_INHERITANCE_IMPLEMENTATION_AUDIT_011.md).
