# R87 View Application mechanics prototype

This package is a **data-free formal mechanics fixture plus protocol scaffolding**, not an H1 experiment. It operationalizes a small type-checked View Application task after the source audit found that the current project agenda accepts repair eligibility and specificity only from callers. A 72-entry project-authored template manifest is now present as a draft, but no rendered benchmark rows or model outputs have been created.

The fixture uses the source path pairing from Norvig (1989): `Constraint = I D* S`; `View = I D* V D* C^-1`; Table 3 pairs them as View Application. A closed-world type/disjointness table is an explicit project-defined operationalization: a view repairs a mismatch only when its target type is a subtype of every active `C` constraint on the role. Disjoint declarations at a type class are inherited by descendants over `D`. The runtime derives actual types from `I`, constraints from `C`, role assignment from `F`, and the subtype graph from `D`; it does not consume fixture-side expected-type or closure fields. The disjoint-type sidecar is common input knowledge shared across routes. Missing `F`/`I` evidence returns `INDETERMINATE`. This is not asserted to reproduce KODIAK's semantic evaluator.

The old partial DFA helper collapses different `V` paths when they converge on the same `(marker, concept, state)`. The R87-only DFA runner extends that visited key with the traversed `V` edge. On the specificity fixture, the old helper emits one pair while both an independent regex-path oracle and the new runner emit two. The old helper remains unchanged to preserve earlier result reproduction; R87 A/B/F/O use the same provenance-preserving runner. The R87 decision layer treats the V fact as a source-to-target mapping applied in a constraint-slot context; exact duplicate triples are normalized, while distinct mappings remain distinct candidates. This is a project-level operational hypothesis anchored in Norvig §9.3, not a complete KODIAK view-identity or dominance model; see the 2026-12-10 source recheck and mechanics amendment 003.

From the repository root:

```bash
python scripts/verify_r87_view_application_mechanics.py
python scripts/verify_r87_template_manifest.py
python scripts/verify_r87_scenario_manifest.py
uv pip install --dry-run --python "$(which python)" --require-hashes -r experiments/faustus_r87_view_application/requirements-lock.txt
python experiments/faustus_r87_view_application/download_model.py --model-dir /tmp/r87_bge_small_en_v1_5
```

The verifier checks proposal generation and final decision separately against a separately coded regex-path and type-lattice oracle. It covers no-violation suppression, one repair, a repair plus a path-valid nonrepairing view, no repair, most-specific selection, unresolved ties, D* depths 0–3, inverse-C traversal, a wrong-direction control, a dead-end transition, a cycle, same-origin exclusion, inherited disjointness to a depth-two leaf, missing-evidence `INDETERMINATE`, a gold-metadata-poisoning check, and a deliberately corrupted decision label. Passing this fixture authorizes continued protocol work only; it does not authorize dataset generation or claim any H1/H2/H3 result.
