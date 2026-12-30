# R80 typed-record mechanics (2026-12-08)

Status: **PASS_MECHANICS_ONLY** for an authored, bounded grammar fragment. The success is a compiler/solver mechanics result, not a QUITE data result or architecture result.

## Question and scope

The prior R80 output failed strict ProbLog syntax on every route; R82's typed record showed promise on a separate synthetic task but failed its frozen validity threshold. The next safe question was narrower: can a strict typed record express selected rule, annotated-disjunction, negation, evidence, and query semantics without altering a fixed ProbLog executor?

The new prototype defines `rule`, `ad`, and `qe` records compiled to generic `state(variable,value)` atoms. It preserves signed literals, explicit AD residual mass, and a conditional body. A six-case synthetic fixture uses only project-authored symbols. A separate verifier, which does not import the typed parser/compiler, evaluates the compiled program and an independently named literal oracle in ProbLog 2.3.0.

## Result

All six posterior comparisons agree within 1e-12: 0.656, 0.820, 0.8666666667, 0.600, 1.000, and 0.420. Six malformed records are rejected. The final check reports zero absolute difference for all cases (the last displayed probability differs only below 1e-16 before JSON formatting). ProbLog 2.3.0 was installed in `/tmp/lav-problog-2.3.0` only; repository dependencies were not changed.

Attempt 001 stopped before generation because a manually pre-created output directory triggered the generator's no-overwrite guard. Attempt 002 is retained as a valid three-case precursor. Attempt 003 adds conditional AD, evidence-conditioned negation, and an unconditional conditional-AD query and is the current recorded mechanics result.

## H/T/D/C/U

* **H:** A typed serialization/compiler can preserve this bounded ProbLog fragment with a fixed executor.
* **T:** Compare six independently authored compiled-vs-literal posterior calculations under the exact pinned solver; check malformed input rejection.
* **D:** Six of six posterior pairs match within 1e-12; six invalid records rejected. `PASS_MECHANICS_ONLY`.
* **C:** Both programs may encode the same misunderstanding; the fragment may not cover QUITE target constructs; the result says nothing about learned language-to-symbol mapping.
* **U:** Source target-to-IR conversion, multi-clause records, alias canonicalization, true QUITE negation/evidence semantics, solver edge cases, throughput, memory, and generalization are untested.

## Interpretation and next step

The result resolves one feasibility question: ProbLog 2.3.0 accepts the selected generic-state/AD/negated-literal forms and produces the expected posterior behavior. It does not authorize new payload access and does not show the typed format can represent all existing QUITE targets. Next conduct a fit-target structural inventory and hand-derived conformance fixtures for every source construct, then implement a separately checked parser for a complete grammar. Only after full grammar coverage, source/rights gate, resource gate, and independent protocol review should the fresh dev candidate be considered. The protocol remains `DRAFT_NOT_REGISTERED`; H1/H2/H3 and efficiency are **NOT_TESTED** in this mechanics cycle. Overall objective remains **ACTIVE / NOT COMPLETE**.

## Reproducible artifacts

See [attempt003 report and outputs](../results/r80_typed_record_mechanics_20261208_attempt003/README.md), [prototype](../experiments/r80_typed_records/README.md), [parser/compiler](../experiments/r80_typed_records/record.py), and [fixture generator/verifier](../experiments/r80_typed_records/mechanics_fixture.py).
