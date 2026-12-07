# R98 semantic contract v2 structural audit

**Status: STRUCTURAL_CONSISTENCY_PASS; independent semantic review pending.** A new author-draft contract represents R98's C edges from explicit role-slot nodes, F edges from slot to actual filler, each proposition as a clause with its own edge annotation, and type incompatibility as a separate sidecar.

The validator checked 5 fixtures, 22 clauses, 23 typed edges, and 3 disjointness pairs. All nodes are declared; each relation has the registered source/target node kinds; and every disjointness pair refers to declared types.

This does **not** validate that the English clauses entail their annotations, that the disjointness/repair decisions are correct, or that a symbolic parser is competent. No A-v1/A-v2 scores, model fits, sampled corpus rows, or H1/H2/H3 results were produced. The file is a reviewer-facing specification only; R98 r1 remains unchanged and rejected.

Reproduce from the repository root:

```bash
python scripts/audit_r98_semantic_contract_v2.py
```

`audit_output.json` preserves stdout. `environment.json` records the environment and hashes for the draft and checker.
