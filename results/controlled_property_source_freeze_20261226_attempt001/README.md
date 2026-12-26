# Controlled property-inheritance current source freeze — attempt 001

**Status: `PASS_SOURCE_FREEZE_INTEGRITY_ONLY`; independent review and registered-data gates remain closed.** At clean Git commit `1667a3582b1d151a421e1ea92d45af0d2ecbaa8f` (full SHA in `source_freeze.json`), every entry in the Packet013 16-role source manifest and the whole-study `CODE_SHA256SUMS` matched the current file bytes. The freeze records both inventories and their manifest hashes.

Reproduce from the repository root:

```bash
sha256sum -c research/CONTROLLED_PROPERTY_INHERITANCE_SOURCE_AUDIT_PACKET_013_SOURCE_SHA256SUMS
sha256sum -c experiments/controlled_property_inheritance/CODE_SHA256SUMS
```

This proves source identity only. It is not a source review, approval, resource-gate result, or H1/H2/H3 evidence. No registered worlds, labels, model fits, prediction scores, or confirmation data were created or accessed. The exact current commit is now a stable review target if an independent reviewer returns; any change to a role file invalidates that binding.
