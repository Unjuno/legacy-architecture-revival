# Extraction replay mechanics attempt 004

Status: **PASS_MECHANICS_ONLY**. The independent verifier parses saved raw extraction strings without importing the runtime or model code. On a temporary four-fact world, both a factwise route and a whole-graph route reproduce the exact graph at micro precision/recall/F1 = 1.0. A semantically wrong but schema-valid edge yields one false positive and one false negative. A malformed line counts as a parse error and false negative. A missing line in whole-graph output counts as a false negative. Omitting an expected factwise input row fails the output-integrity check.

Attempts001–003, including harness/verifier failures and one superseded pre-parsed draft output, remain preserved and excluded where stated in their reports. This attempt is a data-free mechanics result, not an H1/H2 extraction result. No model, registered example, or label was used. See the source review [audit](../../research/CONTROLLED_PROPERTY_INHERITANCE_IMPLEMENTATION_AUDIT_002.md).

Reproduce from the repository root:

```bash
python -m py_compile scripts/verify_controlled_property_extractions.py scripts/mechanics_controlled_property_extraction_replay.py
python scripts/mechanics_controlled_property_extraction_replay.py
```
