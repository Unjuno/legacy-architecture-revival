# R98 v2 blind semantic-review packet

**Status: PACKET_VERIFIED_AWAITING_INDEPENDENT_REVIEW.** A no-overwrite builder created a blind packet from the R98 v2 draft: 24 clause rows, three explicit disjointness-sidecar rows, and five opaque case-decision rows. The packet excludes gold edge arrays, intended checks, expected mechanics decisions, and A-v1/A-v2 outputs. A verifier confirmed complete coverage, opaque case IDs, and blank reviewer response fields.

The review guide freezes the review scope and acceptance rule before any responses: every clause must be unambiguous and independently yield the exact directed typed-edge set; sidecars must be consistent with D assertions; and each case decision must agree with the independent graph oracle after unblinding. Any ambiguity or disagreement is preserved and fails or leaves review uncertain; it is not averaged away.

This is a prepared instrument, not completed semantic review. No reviewer responses, corpus rows, model outputs, parser scores, or H1/H2/H3 result exist. The packet can be completed only by an independent reviewer who has not seen the draft gold annotations or parser diagnostics. R98 r1 remains rejected.

Reproduce:

```sh
python scripts/build_r98_blind_review_packet.py
python scripts/verify_r98_blind_review_packet.py
```

The builder refuses to overwrite packet files. Packet and source hashes are in `environment.json`; stdout is in `verification_output.json`.

Packaging note: the first metadata-generation command used an incorrect guide filename and stopped before writing hash metadata. No packet file was changed; the metadata command was corrected and all packet hashes were then recorded in `environment.json`. The verifier output remains the same.
