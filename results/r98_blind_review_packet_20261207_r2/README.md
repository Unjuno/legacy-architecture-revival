# R98 v2 two-phase blind semantic-review packet

**Status: VERIFIED_AWAITING_INDEPENDENT_REVIEW.** Packet r1 is retained but superseded for blinded clause review: its sidecar worksheet included D-edge summaries generated from the contract's gold annotations. A design audit identified that as semantic leakage even though the relation symbols were omitted.

Packet r2 uses two phases. The reviewer first receives only 24 clause rows and records their own directed edge sets. After those answers are frozen, the reviewer receives three sidecar rows and five case-decision rows; the D assertions must be copied from the reviewer's Phase 1 annotations. The sidecar D field is blank in the built packet and is not seeded from gold. Case IDs are opaque, all response fields are blank, and the verification script checks exact clause coverage and sidecar/case coverage.

This verifies packet mechanics and information separation only. It does not constitute human review, validate English entailment, establish baseline adequacy, or authorize an H1 experiment. No model or corpus data was used. R98 remains pre-data; H1/H2/H3 are NOT_RUN.

Use the [r2 review guide](../../research/R98_V2_BLIND_SEMANTIC_REVIEW_GUIDE_R2.md) and the versioned packet CSVs under `research/`. Reproduce with:

```sh
python scripts/build_r98_blind_review_packet_r2.py
python scripts/verify_r98_blind_review_packet_r2.py
```

The builder refuses to overwrite. Source/packet hashes are in `environment.json`; raw verification output is `verification_output.json`.
