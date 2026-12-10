# LogicNMR bounded enumeration amendment 001 (2026-12-10)

## Reason

The first bounded enumeration followed the stated rule syntax and considered every consistent literal fact set. It found zero-extension cases even under an inclusive self-rule ban. However, the paper's generation description additionally says initial facts are drawn by instantiating prerequisite literals or negations of justification literals. The broad test therefore included fact/theory combinations outside that described source pool. Preserve its result as a bounded counterexample to the *listed rule restrictions alone*, then run this separately preregistered source-pool sensitivity check.

- **H:** When using the stronger inclusive rule restriction and restricting initial facts to 1–2 consistent literals from the union of prerequisite literals and negated justification literals, every retained theory/fact case in the same two-atom, at-most-two-rule fragment has exactly one extension.
- **T:** Exhaustively enumerate the identical rule language/theory space as the prior attempt, but retain only consistent fact masks of size 1 or 2 contained in that source-derived literal pool. Exclude empty candidate pools. Enumerate all candidate extensions per case with the same Reiter `E=Γ(E)` implementation. Report counts and counterexamples.
- **D:** Bounded PASS if every resulting case has exactly one fixed point; FAIL if any has zero or multiple. Even a PASS only supports this finite source-pool fragment, not the paper's general theorem or exact generator.
- **C:** The paper's generator may apply additional constraints (e.g. how rules are chained, sampled, or paired with facts); this source-pool abstraction may remain broader than actual data. Predicate-domain grounding, multiple constants, and first-order rules are not tested.
- **U:** No corpus data, code or individual sample is inspected. This cannot determine whether the published JSON contains any counterexample.

This is exhaustive finite enumeration; no seed or confidence interval applies.

## Outcome (attempt003)

The preregistered source-pool hypothesis **fails in this bounded fragment**. Under the inclusive self-rule ban, 308 one-rule and 27,654 two-rule theories were admitted; after restricting to consistent 1–2-fact subsets of each theory's source-described fact pool, exhaustive fixed-point checking found 12,225 zero-extension cases, 143,365 unique-extension cases, and no multiple-extension cases. One minimal counterexample is facts `{p}` and default `p:q/¬p`: its prerequisite is a permitted initial fact; its justification is a different literal; its conclusion differs from the prerequisite; the negation of its justification (`¬q`) is not a rule conclusion; and there is no self-rule conflict. Nevertheless, the default fires and makes `p ∧ ¬p`, while any candidate extension containing `¬q` blocks the rule and fails the fixed-point equation. The paper's stated syntax and fact-source condition do not exclude this case on a literal reading. The paper's generator may have an unstated complement-conflict filter; therefore classify the result as `FAIL_BOUNDED_SOURCE_POOL_ABSTRACTION; GENERATOR_MATCH_UNCERTAIN`, not as evidence about any released JSON row. Exact output is in attempt003; attempt002's import failure is preserved separately.
