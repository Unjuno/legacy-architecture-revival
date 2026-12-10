# LogicNMR source-fact-pool enumeration attempt 003

**Outcome:** `FAIL_BOUNDED_SOURCE_POOL_ABSTRACTION; GENERATOR_MATCH_UNCERTAIN`.

This corrected runner completed the preregistered exhaustive enumeration with the inclusive self-rule ban and initial facts restricted to 1–2 consistent literals drawn from the union of prerequisite literals and negated justification literals.

| Quantity | Count |
| --- | ---: |
| Admitted one-rule theories | 308 |
| Admitted two-rule theories | 27,654 |
| Theory/fact cases with one extension | 143,365 |
| Theory/fact cases with zero extensions | 12,225 |
| Theory/fact cases with multiple extensions | 0 |

The minimal counterexample in the archive is facts `{p}` and default `p:q/¬p`. Fact `p` is in the prerequisite-derived fact pool. The default passes the inclusive no-negated-justification-conclusion restriction because `¬q` is not a rule conclusion. Its conclusion `¬p` is a different literal from its prerequisite `p`. But it fires and contradicts the fact. An extension containing `¬q` disables the rule yet does not satisfy the fixed-point condition; candidates without `¬q` trigger the contradiction. Thus there is no Reiter fixed point under the stated standard semantics.

This falsifies uniqueness/existence for the **bounded abstraction of the written constraints and fact pool**. It does not establish the authors' actual generator emitted this theory: the generation text may intend “different from prerequisite” to exclude a complementary literal or may omit a consistency filter. No upstream JSON or code was read. The result is a source-specification/reproducibility blocker, not an item-level benchmark finding.

## Reproduction

From project root, after the import-path correction in attempt003:

```bash
python experiments/logicnmr_semantics/enumerate_source_fact_pool.py
```

Raw counts and first counterexamples are preserved in [`source_fact_pool.json`](source_fact_pool.json). The frozen protocol is [enumeration amendment001](../../research/LOGICNMR_SEMANTIC_ENUMERATION_AMENDMENT_001_20261210.md). The initial import-failure attempt is preserved in [attempt002](../logicnmr_semantics_20261210_attempt002/README.md).
