# R87 finite View Application extension, attempt 001

Status: **FAIL_MECHANICS** under preregistered criterion. The failure is preserved; this attempt was not repaired or rerun.

## Frozen question and method

The protocol was committed at `15e69915921c849d7e18026a16890f6b7918b40c`; the runner was committed at `f43b1662297c8928a2ed4f0834848af048ea2659` before execution. Command:

```bash
python scripts/verify_r87_finite_mechanics_extension.py
```

It enumerated the preregistered 384 configurations formed from six view bundles, violation on/off, D-depth 0–3, V direction, D-cycle and disconnected dead-end controls. The runtime path candidates and decisions were compared with the previously frozen direct regex-path/type-lattice oracle. No corpus, language template, model, external service, or held-out data was used.

## Outcome

- 384/384 configurations executed; 368 matched; 16 failed the final-decision comparison.
- Path candidate sets matched in all 384 configurations.
- All 16 failures are the `same_target_two_edges` view bundle with a true violation; they span all four D depths and both cycle/dead-end settings. The 16 rows have 16 distinct input graph hashes.
- Oracle decision: `ACCEPT [Shared]`; runtime decision: `NO_REPAIR []`.
- The runner reported 220 unique input graph hashes across all 384 labeled configurations; duplicate hashes arise from control combinations that do not change the graph.

## Bounded diagnosis

The frozen `build_case` helper ignores the view tuple's descriptive name when constructing graph facts. Its two same-target entries therefore emit the exact same triple `(Bad, V, Shared)` twice. The decision path at `experiments/faustus_r87_view_application/mechanics.py:112-116` collects matching `V` facts into a list and skips a candidate unless the list length is exactly one. This explains the observed `NO_REPAIR` output when a duplicate triple is present. Because graph facts are logically set-like, duplicate-edge idempotence is a reasonable desired invariant; however, the input contract does not yet explicitly state whether duplicate facts are allowed or normalized. We therefore classify this as a concrete robustness/specification discrepancy, not as a demonstrated failure on distinct view identities or a claim about Norvig/KODIAK.

A prospective follow-up must preserve this failed result, freeze whether graph inputs are sets or multisets, and test both canonicalized facts and genuinely distinct V source edges before changing runtime code. No patch was made in this attempt.

## Interpretation

This attempt does not validate the formal task semantics, language mappings, H1/H2/H3, speed/memory, or historical causes. The result identifies one narrow final-decision robustness gap in the project implementation. Independent human review remains required before any R98 language corpus or model work. Overall goal remains ACTIVE / NOT COMPLETE.
