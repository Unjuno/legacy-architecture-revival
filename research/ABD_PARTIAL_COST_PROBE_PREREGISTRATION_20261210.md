# ABD-Partial cost-path probe preregistration (2026-12-10)

## Status and scope

Pre-registered before the toy calculation. This is a **data-free semantic counterexample probe**, not a benchmark experiment and not an execution of upstream Z3 code. No published ABD data, examples, caches, predictions or model outputs are used.

- **H:** For an ABD-Partial instance where multiple completions satisfy the fixed theory and induce different `|alpha|`, an arbitrary satisfying completion's cost is not in general the minimum required by best-case cost semantics.
- **T:** Enumerate every completion for a two-element domain `{a,b}`, with unknown atoms `R(a,a)` and `R(b,a)`, theory `∃x R(x,a)`, and fixed formula `alpha(x) := R(x,a)`. Compute validity, all satisfying-completion costs, and the exact minimum by direct Boolean enumeration. Independently compare that quantity with what an arbitrary satisfying witness is permitted to report. Do not invoke or install Z3, read benchmark payload, or use upstream model/cache results.
- **D:** Confirm the semantic counterexample if the theory is satisfiable and satisfying completions have more than one alpha cost, with minimum strictly below at least one valid witness cost. If every valid completion has identical cost, this probe does not support H.
- **C:** The chosen simple theory may not resemble the released instances; a separate canonical published pipeline could have corrected this path; a specific Z3 run may happen to return a minimum-cost witness. None of those possibilities changes whether the generic path guarantees minimization.
- **U:** This does not execute the pinned evaluator, establish that a released instance exercises the issue, or measure whether paper tables/caches are affected. It only tests the semantic distinction on one authored toy world.

No multi-seed requirement applies to exhaustive enumeration of this finite world; there is no stochastic fitting or sampling.
