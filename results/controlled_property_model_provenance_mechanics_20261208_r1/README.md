# Controlled-property model provenance mechanics r1

Status: `PASS_MECHANICS_ONLY`.

The synthetic schema-v2 bundle fixture now includes a mandatory `runner_report` and checks pinned model provenance without copying checkpoint binaries into a result bundle. The valid no-binary bundle passes. Mutation cases reject an incorrect checkpoint revision/preflight binding, a modified loaded weight SHA-256, a tokenizer Git-blob mismatch, and a missing runner-loaded file. Existing data-inventory, learned-head, report hash, confirmation authorization and lane-policy mechanics also continue to pass. Separate real H1 and H2 mechanics runner smokes load the pinned MiniLM and FLAN snapshots and record each model/tokenizer/config file identity; [the report](actual_loader_smoke.json) preserves those hashes and the source input hashes.

This test never downloaded or loaded models or task data. It validates consistency checks only; source review is still needed to trust that a production runner reports the bytes it actually loaded. See [Amendment 021](../../research/CONTROLLED_PROPERTY_INHERITANCE_AMENDMENT_021.md) and [Audit 018](../../research/CONTROLLED_PROPERTY_INHERITANCE_IMPLEMENTATION_AUDIT_018.md).

Reproduce with:

```bash
python scripts/mechanics_controlled_property_run_manifest.py
```
