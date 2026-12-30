# LogicNMR semantic fixture attempt 001

**Outcome:** bounded two-rule fixture `PASS`; restricted-theory enumeration `FAIL_BOUNDED_SOURCE_POOL_ABSTRACTION; GENERATOR_MATCH_UNCERTAIN`. This is not benchmark evidence, an ASP reproduction, or an efficiency result.

## Two-rule update/retraction fixture

The preregistered theory is `bird(a): ¬injured(a) / fly(a)` and `injured(a): / ¬fly(a)`, initially with fact `bird(a)`. Adding `injured(a)` defeats the first default and activates the second. Both operational forward closure and exhaustive candidate-extension fixed-point checking agree on exactly one extension at each stage:

- Before update: `{bird(a), fly(a)}`; `fly(a)=T`, unrelated `swim(a)=M`; proof trace uses `r1`.
- After update: `{bird(a), injured(a), ¬fly(a)}`; `fly(a)=F`, unrelated `swim(a)=M`; proof trace uses `r2`.

The fixtures pass the paper's stated bound on literals in prerequisites/justifications and the no-negated-justification-conclusion check. This verifies only these authored finite cases.

## Self-conflicting default edge case

Amendment001 considers facts `{p(a)}` and default `p(a):q(a)/¬q(a)`. It meets the stated literal bounds and differs from its prerequisite. If “no other default rule” means only a *distinct* other rule, this one-rule theory passes that condition. Exhaustive enumeration of all 16 candidate extensions finds zero `E=Γ(E)` fixed points under standard Reiter semantics. If the intended constraint also excludes a rule's own conclusion from negating its justification, the theory is disallowed. This is a restriction-scope ambiguity, not a definitive refutation of the paper's intended claim.

## Bounded exhaustive checks

A broader two-atom enumeration and source-fact-pool sensitivity run are recorded separately in [attempt003](../logicnmr_semantics_20261210_attempt003/README.md). Under the stronger inclusive no-negated-justification-conclusion rule, the source-pool abstraction still yielded 12,225 no-extension cases. This shows the visible source restrictions as transcribed do not suffice in this bounded fragment; exact generator correspondence is unknown.

## Reproduction

From the project root:

```bash
python experiments/logicnmr_semantics/fixture.py
python experiments/logicnmr_semantics/self_conflicting_default.py
```

Both scripts use only the Python standard library. Raw results are [`fixture.json`](fixture.json) and [`self_conflict.json`](self_conflict.json). Protocols are [fixture preregistration](../../research/LOGICNMR_SEMANTIC_FIXTURE_PREREGISTRATION_20261210.md) [amendment001](../../research/LOGICNMR_SEMANTIC_FIXTURE_AMENDMENT_001_20261210.md), and [enumeration amendment001](../../research/LOGICNMR_SEMANTIC_ENUMERATION_AMENDMENT_001_20261210.md). No upstream LogicNMR payload/code was accessed. No independent ASP translation or general uniqueness proof was attempted.
