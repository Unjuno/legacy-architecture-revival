# LogicNMR restricted-default enumeration preregistration (2026-12-10)

## Scope

This bounded exhaustive audit follows the self-rule ambiguity in amendment001. It is not a proof of the general theorem, does not reproduce the upstream ASP code, and uses no released data.

- **H:** In the fragment with two propositional atoms, consistent literal facts, at most two default rules, prerequisites of 0–2 literals, justifications of 0–2 literals, and literal conclusions, the inclusive restriction (no negated justification occurs as any rule conclusion, including itself) yields exactly one Reiter fixed point per theory/fact set. The literal “other rule” restriction (checking only distinct rule conclusions) admits zero- or multiple-extension cases.
- **T:** Enumerate the complete 2-atom language `{p, ¬p, q, ¬q}`; all premise/justification subsets of size 0–2; all literal conclusions; all unordered rule sets of size 0, 1, or 2; and every consistent fact set over these atoms. For every retained theory/fact pair, enumerate all 16 candidate extensions and compute `Γ(E)` by a finite Reiter closure procedure. Report exact counts under both restriction readings, extension-count histogram, and first counterexamples. No random sampling or external solver.
- **D:** Confirm the bounded claim only if every theory/fact pair accepted by the inclusive condition has exactly one fixed point, and at least one theory accepted by the literal distinct-other condition has 0 or >1 fixed points. Any inclusive-condition counterexample is a bounded FAIL and requires halting the candidate; absent counterexamples is only a finite PASS.
- **C:** The paper's actual generated instances may satisfy additional construction constraints that exclude some syntactically permitted theories. Two atoms/two rules cannot establish the theorem for arbitrary predicate count, first-order quantification, or larger rule sets. The result depends on standard Reiter fixed-point semantics and the paper's prose transcription.
- **U:** No upstream JSON, code, generator, or sample is touched. The restricted-case enumeration cannot establish what the authors intended by “other,” whether their released corpus obeys an inclusive condition, or whether their ASP program matches the prose.

This is exhaustive deterministic finite enumeration; training seeds and confidence intervals do not apply.
