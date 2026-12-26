# R82 order-invariant typed-record parser mechanics

Date: 2026-12-26. Status: **`EXPLORATORY_PASS_BOUNDED_CANONICALIZATION_MECHANICS`; H1 FOLLOW-UP NOT_RUN.** The finite design and implementation were added together before execution, so this is not preregistered confirmatory evidence. It is a data-free feasibility check motivated by R82 attempt002's saved failure classification. It does not reopen or repair that development split.

## H / T / D / C / U

- **H:** In R82's typed record grammar, the order of distinct evidence pairs and CPT parent-condition pairs does not change their meaning. A parser that canonicalizes those pairs by the registered network schema should compile every valid ordering to the same canonical ProbLog program.
- **T:** Exhaustively enumerate every ordering of each subset of three distinct parent/evidence aliases (16 orderings per grammar: empty plus all nonempty permutations). Compare the new parser output with a separately implemented canonical renderer. Separately require rejection of duplicate, unknown, invalid-value, self-parent, malformed-field, and query/evidence-overlap inputs.
- **D:** `PASS_BOUNDED_CANONICALIZATION_MECHANICS` requires exact canonical IR and ProbLog-source equality for all 32 valid CPT/QE permutations and rejection of all 8 malformed controls. Any mismatch is `FAIL`; unexecuted is `NOT_RUN`.
- **C:** The finite fixtures share a small hand-authored schema and do not establish that model outputs can be repaired without changing semantics on arbitrary networks. Sorting is valid only because CPT conditions and QE evidence are conjunctions over distinct aliases; duplicates and query/evidence overlap remain invalid.
- **U:** No model, training data, development data, prediction, task score, H1/H2/H3 result, speed result, or historical-cause claim is produced. The fresh-split follow-up remains a separate preregistration requirement.

## Rationale and boundary

R82 attempt002's descriptive classification counted 220/253 invalid B17 query records as failing a network-schema ordering check. The classification explicitly did not repair, reorder, recompile, or estimate any hypothetical score. This mechanics study tests only whether reordering distinct conjunction members is semantics-preserving. It cannot be used to estimate the gain on the old split. A future H1 attempt must use new fit/development network seeds, new alias and language-template inventories, new model seeds, and an independently audited split; it must keep the direct-source A route, typed-record B route, and gold O diagnostic paired and apply the already stated adequacy gate unchanged.

The implementation adds `record_order_invariant.py`; historical `record.py` and R82 attempt001/002 artifacts remain unchanged. The parser sorts parent/evidence pairs to schema order before compilation and continues to reject duplicate aliases and structurally invalid records. Because implementation and finite design were prepared in the same change set, the result establishes only this implementation's bounded behavior; a fresh H1 follow-up needs a separate frozen preregistration/code/data sequence.

## Reproduction

From repository root:

```bash
python experiments/r82_typed_ir/verify_order_invariant_mechanics.py
```

The initial exploratory run is archived in [attempt001](../results/r82_order_invariant_parser_20261226_attempt001/README.md); a clean-tree replay at commit `da2ff90` is archived in [attempt002](../results/r82_order_invariant_parser_20261226_attempt002/README.md). Overall research objective remains **ACTIVE / NOT COMPLETE**.
