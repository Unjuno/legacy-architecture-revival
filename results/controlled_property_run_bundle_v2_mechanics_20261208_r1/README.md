# Run bundle schema v2 mechanics

Date: 2026-12-08

This archive records synthetic integrity-mechanics results for schema v2. The fixtures cover named fit/evaluation inputs, measured seed/partition/scale inventory, missing records/seeds, partition leakage, audit-role omission, learned-head omission/swaps, changed fit inputs/configuration, report hash mismatches, and confirmation authorization.

All five reports must say `PASS_MECHANICS_ONLY`. These are not registered experiment data, model outputs, hypothesis results, or evidence of architecture efficiency. The fixture's synthetic predictions and weights exist only in temporary directories and are not archived.

Reproduce from the repository root:

```sh
python scripts/mechanics_controlled_property_dataset_audit.py
python scripts/mechanics_controlled_property_run_manifest.py
python scripts/mechanics_controlled_property_prediction_replay.py
python scripts/mechanics_controlled_property_timings.py
python scripts/mechanics_controlled_property_confirmation_gates.py
```

The JSON output of each command is preserved alongside this file. Full decisions and remaining gaps are in [Audit 010](../../../research/CONTROLLED_PROPERTY_INHERITANCE_IMPLEMENTATION_AUDIT_010.md) and [Amendment 015](../../../research/CONTROLLED_PROPERTY_INHERITANCE_AMENDMENT_015.md).
