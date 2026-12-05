# R13 template source inventory and partition

This frozen manifest extracts the eight literal candidate arrays from the pinned StepGame `Code/template.py` source at commit `5e6aff1563a6d7f46ee1f1aeff98b94e68c29005`. It contains no released dataset examples. Upstream raw SHA-256: `c9ff684b7674a2c8c11af6d584619c24786d704d6eaa031d28d50e3983db0c02`; retained whitespace-normalized snapshot SHA-256: `cf52485abf559c2e389407f83410868b8422f957bdfda4642ae6057c496ab5f2`.

The inventory retains all 214 source strings and their stable `(helper, source_index)` IDs. Seven direction/argument defects identified during manual preflight are marked ineligible with reasons, leaving 207 eligible strings. Their original helper-specific placeholder substitution orders and target-relative vectors are recorded. Eligible IDs partition into 123 train, 39 validation and 45 reserved-test IDs; exact normalized duplicate text is kept in one partition. Per-helper counts appear in `manifest.json`.

Recreate and validate the extraction with:

```sh
python scripts/r13_template_manifest.py
python scripts/verify_r13_template_manifest.py
```

To regenerate the JSON files, the extraction script supports `--write` only when the output files do not already exist. The independent verifier checks source digest, source literal arrays, stable IDs, exclusions, helper substitution mappings, partition coverage/disjointness, per-pool coverage, and exact-text split leakage. Current status: **PREFLIGHT PASS; NO EXAMPLES GENERATED; NO MODEL RUN**. The seven exclusions are a project-side manual semantic review and are not claims about the official released benchmark.
