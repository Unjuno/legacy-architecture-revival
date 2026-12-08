# Controlled property-inheritance implementation audit 020

Date: 2026-12-08. Scope: confirmation finalizer integration with Amendment 022 statistics output. This is a same-project implementation review and synthetic mechanics check, not an independent second-person source audit.

## Findings addressed

The prior gate finalizer recomputed per-seed adequacy from prediction replay but did not require the statistics artifact or any confidence intervals. The manifest verifier required a PASS statistics status and replay hashes, but confirmation eligibility could still omit interval coverage from its policy inputs.

The finalizer now loads the hash-bound statistics artifact, checks its prediction/extraction/timing replay report hashes, and requires every route-pair interval for the selected run routes and cells. Shared eligibility blocks all lanes when statistics are missing or incomplete; after global checks pass, lane-specific H1/H2 adequacy and H3 coverage continue independently. Confidence bounds must be finite and ordered; speed ratio bounds must be positive.

## Verification and limits

`python scripts/mechanics_controlled_property_gate_finalizer.py` reports `PASS_MECHANICS_ONLY`; it accepts a complete synthetic interval matrix, rejects a missing matrix and absent global statistics checks, and preserves the lane-specific behavior. `py_compile` passes for the changed modules. No registered inputs were read.

This does not establish correctness of production statistics from model outputs, independent source audit, confirmation eligibility for any actual run, or H1/H2/H3. The integrated run orchestrator and full budget gate remain outstanding.
