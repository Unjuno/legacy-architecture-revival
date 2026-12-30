# R87 View Application mapping identity diagnostic — attempt 003

**Status: `PASS_MAPPING_IDENTITY_MECHANICS` (7 registered cases; data-free diagnostic only).**

This attempt tests amendment 003's source-target mapping identity hypothesis against a separately coded finite path/type-lattice oracle. A candidate is identified by its V-edge source, target and violated slot; target type specificity is still evaluated through the D hierarchy. The contract is source-anchored by Norvig (1989) §9.3, but exact candidate identity and dominance remain project-level formalizations because the paper does not define them completely.

All seven cases match the oracle on path pairs and final decisions. Checks include duplicate-fact idempotence, two distinct source mappings to one target (defer), selection of a more-specific target, an incomparable-target tie (defer), reversed-edge and no-violation controls. Six canonical graphs were tested; one case is a duplicate-input perturbation of another.

## Compatibility with the earlier verifier

The earlier `scripts/verify_r87_view_application_mechanics.py` was run after the implementation changed. It stops at its first case (`one_repair`): its old output schema expects `views: ["Repair1"]`, while the current runtime returns `views: ["Bad->Repair1@patient"]`. This is an **output-contract incompatibility**, not evidence that the new registered mechanics disagree with their oracle. The old run stops at that first assertion, so the remaining ten cases were not checked under the new schema. The earlier 11-case pass remains valid only for amendment 002's target-level output contract; it must not be presented as a pass for amendment 003. A schema-aware current-contract regression suite remains needed.

## Reproduction

From repository root, on Python 3.12.14:

```bash
python scripts/check_r87_mapping_identity_diagnostic.py
```

The archived report binds the run to source commit `53f8bf24b332c0f22cc125c3463b1de445be546b` and records exact facts, canonical graph hashes, oracle/runtime outputs, interpreter and platform. The independent finite oracle helpers are copied in `oracle_source.py`; the exact executed runner is copied in `runner.py`.

This diagnostic contains no language examples, learned representations, model comparisons, benchmark timing or memory measurements. It establishes no H1/H2/H3 result, historical-cause claim, or efficiency advantage. The result is `PASS` only for the seven declared mechanics checks; the broader research objective remains active.
