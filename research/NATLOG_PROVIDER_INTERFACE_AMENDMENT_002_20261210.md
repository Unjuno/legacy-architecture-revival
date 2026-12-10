# Amendment 002 — abstention-before-provider call expectation

Date: 2026-12-10. Status before rerun: **PREREGISTERED MECHANICS VERIFIER CORRECTION; NO DATA ACCESS.**

Attempt002 correctly rejected the unsupported inserted-token fixture before calling A/B/C, but its verifier incorrectly required B/C to make two directional requests for every fixture. This amendment fixes only the verifier expectation; it does not change the engine, fixture inputs, evidence semantics, answer map, or decision gates.

For supported one-substitution fixtures, each B/C directional provider must be called twice (original and swapped pair). For an unsupported target or alignment shape, A/B/C must make zero calls. The expected call inventory is now explicit per case. An attempt passes this check only when the observed calls match that inventory and all valid outputs/abstentions match Amendment 001.

This is a data-free implementation correction. No WHiC/FraCaS payload, WordNet query, model fit, or inference label is authorized by this amendment.
