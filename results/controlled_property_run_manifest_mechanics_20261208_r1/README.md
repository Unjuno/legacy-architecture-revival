# Controlled property-inheritance run-manifest mechanics r1

**Status: `PASS_MECHANICS_ONLY`.** All checks used temporary synthetic bundles. No registered worlds, model outputs, or task scores were produced.

Run from the repository root:

```sh
python scripts/mechanics_controlled_property_run_manifest.py
```

The fixture passes eight cases: valid development bundle; artifact-byte mutation rejection; replay cross-hash mismatch rejection; wrong pinned model identity rejection; missing confirmation authorization rejection; eligible confirmation bundle acceptance; authorization-to-development-manifest hash mismatch rejection; and Git-blob SHA-256 lookup. The complete JSON output is in `mechanics_report.json`.

The verifier is at `scripts/verify_controlled_property_run_manifest.py`; the frozen contract is [Amendment 012](../../../research/CONTROLLED_PROPERTY_INHERITANCE_AMENDMENT_012.md), with findings in [implementation audit 007](../../../research/CONTROLLED_PROPERTY_INHERITANCE_IMPLEMENTATION_AUDIT_007.md).

This only validates hash-binding mechanics. It does not establish correctness of upstream reports, validate a real model run, adjudicate H1/H2/H3, or support any efficiency claim. A real manifest remains impossible until the integrated runner, production timing replay and gate finalizer exist. Registered data remain gated.

## SHA-256 inventory

This archive contains its `mechanics_report.json` and this README. The source inputs are covered by the experiment-level `CODE_SHA256SUMS` and `DESIGN_SHA256SUMS` inventories.
