# H2 extraction scope mechanics

Status: `PASS_MECHANICS_ONLY`. This checks only the extraction replay's preregistered route/world inventory; it does not run FLAN-T5, score a model, or establish H2.

A generated synthetic seed-11 development group of 100 small worlds was passed to the independent replay. The scope rules select exactly five world indices using the frozen SHA-256/PCG64 H2 sampler. The fixture emits synthetic gold graph strings only for those five C worlds; D has no extraction output. Replay accepts that complete scoped inventory, rejects one omitted selected record, and rejects a C record outside the selected five. The synthetic gold output is an integrity fixture and must not be reported as model quality.

Reproduce with:

```bash
python scripts/mechanics_controlled_property_extraction_scope.py
```

The report is in `mechanics_report.json`. The scope runner uses generated temporary worlds in memory; no registered run bundle or model outputs were created. See [Amendment 019](../../research/CONTROLLED_PROPERTY_INHERITANCE_AMENDMENT_019.md) and [Audit 014](../../research/CONTROLLED_PROPERTY_INHERITANCE_IMPLEMENTATION_AUDIT_014.md).
