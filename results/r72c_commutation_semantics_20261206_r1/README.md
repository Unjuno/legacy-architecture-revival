# R72c LogicBench(Aug) commutation semantics audit

**Decision: `UNRESOLVED_PARSE`; independent row-level verifier: PASS.** The amended audit covered the complete 600-question commutation Aug subset (150 contexts) from the pinned author release. It parsed 271 rows into the declared Boolean schema `(P OR Q) entails (A OR B)`. All 271 source labels matched exhaustive truth-table entailment. The other 329 rows could not be mapped to a context atom under the preregistered exact/limited-negation grammar. They were retained as unresolved, not dropped or relabeled. The gate requires all 600 rows to parse, so the family-level decision remains unresolved.

The independent verifier recomputed the pinned source hash, every resolved row hash and atom mapping, all 271 oracle labels, and total/parsed/unresolved counts; it reports PASS with zero audit discrepancies. This means the verifier agrees with the audit output, not that the whole family passed semantic validation. No model was trained and no H1/H2/H3 claim or runtime measurement was made. `LogicBench(Eval)` remained unopened.

## Interpretation

For the parsed subset, the formalization supports classical commutativity labels. This cannot be generalized to the 329 unresolved rows, the other seven propositional families, human-verified Eval, natural-language generalization, or the linear baseline failures in other rules. The inability of a deliberately narrow parser to resolve 54.8% of this family motivates a different source or a new independently justified parser protocol. This frozen data is not to be tuned until semantic mismatch rows disappear.

## Reproduction

From the repository root, with Python 3.12 standard library only:

```bash
python scripts/run_r72c_commutation_audit.py --output results/r72c_commutation_semantics_20261206_r1
python scripts/verify_r72c_commutation_audit.py --output results/r72c_commutation_semantics_20261206_r1
```

The runner refuses to overwrite an existing attempt. Raw audit rows retain SHA-256 identifiers, indices, atom IDs/polarities, source labels and oracle labels, but no context/question text. The source file is archived byte-exact in the R72a r2 source tree. `SHA256SUMS` covers the summary, row output, verification, and environment record. The preregistration and scope amendment are [R72c](../../research/R72C_LOGICBENCH_AUG_SEMANTICS_AUDIT.md) and [amendment 001](../../research/R72C_AMENDMENT_001.md).
