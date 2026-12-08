# Route-aware answer replay mechanics, r3

Date: 2026-12-08. Status: **PASS_MECHANICS_ONLY**.

This attempt adds a check for an entirely missing H2 seed/partition input group, which r2 could not identify from partial input alone. Amendment 008B freezes the explicit `--expected-h2-groups` contract and requires the run manifest to bind the complete audited input hash and audit-report hash. The fixture declares `11:development` while providing no worlds; the independent verifier rejects it with `h2_scale_group_inventory_mismatch`.

All r2 cases also pass: same query across A/B routes, overlapping E/G Q={1,4,16} cells (42 rows), changed answer counted as a model error, and duplicate/missing/unknown/wrong-world/bad-proof controls. No registered examples, labels, model weights or model outputs were used. H1/H2/H3 remain NOT_RUN.

Reproduce from repository root:

```bash
python -m py_compile scripts/verify_controlled_property_predictions.py scripts/mechanics_controlled_property_prediction_replay.py
python scripts/mechanics_controlled_property_prediction_replay.py
```

This does not establish the completeness of a real invocation by itself; a frozen manifest and passing independent dataset audit remain required.
