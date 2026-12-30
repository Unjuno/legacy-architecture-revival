# LogicNMR semantic fixture amendment 001 (2026-12-10)

## Reason and scope

The primary paper's prose says the negation of a justification may not appear as the conclusion of “any other default rule.” The word “other” can exclude the same rule, while a stronger reading would exclude its own conclusion too. Under standard Reiter semantics, a self-defeating default may have no extension. This amendment preregisters a data-free edge case to make the ambiguity concrete. It does not inspect or model any released sample.

- **H:** Under a literal self-excluding interpretation of “other,” the permitted syntax may admit a default theory with no Reiter extension; under an inclusive interpretation, that theory is excluded. Thus the uniqueness/existence claim depends on a restriction interpretation not resolved by the sentence alone.
- **T:** One-constant propositional theory with facts `{p(a)}` and one default `p(a) : q(a) / ¬q(a)`. Prerequisite and justification are single literals; conclusion is a literal and differs from the prerequisite. Exhaustively enumerate all candidate extensions over `{p, ¬p, q, ¬q}` and compute Reiter `Γ(E)`. Report separately whether the theory passes (i) the literal “no other rule” check that excludes only distinct rules' conclusions, and (ii) a stronger check that also excludes self-conclusions.
- **D:** Record `UNCERTAIN_SCOPE_AMBIGUITY` if the self-excluding reading admits the rule but no fixed point exists, while the inclusive rule fails the stronger restriction. Do not claim a counterexample to the paper's intended theorem if the intended restriction includes self.
- **C:** The authors may intend “any other default rule” colloquially to include the rule itself, may impose an omitted construction-time constraint, or may generate no instance in this edge case. The actual corpus/generator is not accessed, so occurrence is unknown.
- **U:** This finite counterexample checks standard propositional Reiter semantics as transcribed; it does not reproduce the paper's ASP implementation or establish that their generated theories contain such defaults. It makes no H1/H2/H3 or runtime claim.

No randomness or external dependency applies; enumerate every candidate extension.
