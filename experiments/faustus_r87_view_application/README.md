# R87 View Application mechanics prototype

This package is a **data-free formal mechanics fixture**, not an H1 experiment. It operationalizes a small type-checked View Application task after the source audit found that the current project agenda accepts repair eligibility and specificity only from callers. No corpus rows, model outputs, or language templates are included.

The fixture uses the source path pairing from Norvig (1989): `Constraint = I D* S`; `View = I D* V D* C^-1`; Table 3 pairs them as View Application. A closed-world type/disjointness table is an explicit project-defined operationalization: a view repairs a mismatch only when its target type is a subtype of every active `C` constraint on the role. This is not asserted to reproduce KODIAK's semantic evaluator.

The old partial DFA helper collapses different `V` paths when they converge on the same `(marker, concept, state)`. The R87-only DFA runner extends that visited key with the traversed `V` edge. On the specificity fixture, the old helper emits one pair while both an independent regex-path oracle and the new runner emit two. The old helper remains unchanged to preserve earlier result reproduction; R87 A/B/F/O use the same provenance-preserving runner.

From the repository root:

```bash
python scripts/verify_r87_view_application_mechanics.py
```

The verifier checks proposal generation and final decision separately against a separately coded regex-path and type-lattice oracle. It covers no-violation suppression, one repair, a repair plus a path-valid nonrepairing view, no repair, most-specific selection, unresolved ties, D* depths 0–3, inverse-C traversal, a wrong-direction control, a dead-end transition, a cycle, same-origin exclusion, and a deliberately corrupted decision label. Passing this fixture authorizes continued protocol work only; it does not authorize dataset generation or claim any H1/H2/H3 result.
