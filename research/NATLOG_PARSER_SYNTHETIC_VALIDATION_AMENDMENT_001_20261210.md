# Attempt002 amendment 001 — disambiguate clause predicates before execution

Date: 2026-12-10. This amendment is committed before any attempt002 parser outputs. It changes only exact sentence wording in the frozen plan; hypotheses, target annotations, expected outputs, thresholds, parser asset, and access boundary remain unchanged.

The attempt001 parser mis-tagged the bare construction `Dogs bark loudly` as `Dogs` (PROPN compound) + `bark` (NOUN root). Since the frozen attempt002 plan contains several bare `dogs bark` consequents, reuse of that wording could make a target-sign result appear to pass under an obviously malformed clause. Replace the bare matrix subject-predicate sequences in S3–S9 with the determiner-bearing `a dog barks`, adding `does not` for the planned matrix-negation cases. S1/S2 already use `A dog ...`; S10 similarly uses `a dog barks`. The exact amended strings are:

| ID | Amended sentence |
|---|---|
| S3 | If stocks rise, a dog barks. |
| S4 | If stocks do not rise, a dog barks. |
| S5 | If stocks rise, a dog does not bark. |
| S6 | If stocks do not rise, a dog barks. |
| S7 | If stocks do not rise, a dog barks. |
| S8 | If stocks do not rise, a dog does not bark. |
| S9 | If stocks do not rise, a dog does not bark. |

The intended consequent target in S7 is now the exact surface token `barks` (VERB, ROOT). Other targets are unchanged. This wording adjustment is an ex ante test-design correction based on attempt001, not an outcome-driven parser or adapter change. The exact amended cases are frozen in the attempt002 runner before its execution. Preserve both plan versions and record all outputs, including parser failures.
