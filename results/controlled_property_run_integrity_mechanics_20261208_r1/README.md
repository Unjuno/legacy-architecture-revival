# Controlled property-inheritance run-integrity mechanics r1

**Status: `PASS_MECHANICS_ONLY`.** All fixtures use temporary synthetic records; no registered data or model outputs were generated.

Reproduce the checks from the repository root:

```sh
python scripts/mechanics_controlled_property_run_manifest.py
python scripts/mechanics_controlled_property_timings.py
python scripts/mechanics_controlled_property_gate_finalizer.py
```

The suites cover manifest tamper and authorization binding, raw timing group coverage/component sums, seed accuracy extraction, lane-specific eligibility, and global gate failures. `mechanics_report.json` stores the corresponding machine outputs.

This validates code mechanics only. It does not validate real measurements, train/infer a model, calculate production bootstrap intervals, or establish H1/H2/H3. The integrated model runner remains unimplemented and registered data remain gated. See [Amendment 013](../../../research/CONTROLLED_PROPERTY_INHERITANCE_AMENDMENT_013.md) and [audit 008](../../../research/CONTROLLED_PROPERTY_INHERITANCE_IMPLEMENTATION_AUDIT_008.md).
