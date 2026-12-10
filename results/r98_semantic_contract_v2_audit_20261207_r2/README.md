# R98 semantic contract v2 audit, attempt r2

**Status: STRUCTURAL_AND_GRAPH_MECHANICS_PASS; English semantic review pending.** Attempt r1 passed only node-kind checks and missed that a `Constraint = I D* S` path needs an event individual linked by `I` to a frame type before the `S` edge. The v2 draft was corrected to include that edge in all three composed cases; the unnecessary `Bad -> BadParent` edge was removed from the single-repair case.

The r2 checker verifies five fixtures, 24 clauses, 25 typed edges, and three disjointness pairs. It also translates the three composed fixtures into graph facts and compares both path proposals and final decisions against the separate R87 regex-path/type-lattice oracle. All three match their declared mechanics results: `ACCEPT [Repair]`, `NO_REPAIR []`, and `ACCEPT [RepairTwo]`.

This remains a graph-only mechanics check. It does not validate that the English clauses entail the edges, that the sidecar assertions are semantically justified, or that A is a competent/non-ceiling baseline. No language model, sampled corpus rows, train/dev split, or H1/H2/H3 result was produced. The r1 archive remains immutable and records the earlier, incomplete check.

Reproduce from repository root:

```bash
python scripts/audit_r98_semantic_contract_v2.py
```

`audit_output.json` includes every graph-mechanics comparison. `environment.json` binds the draft, structural checker, independent R87 verifier/runtime, and raw output.
