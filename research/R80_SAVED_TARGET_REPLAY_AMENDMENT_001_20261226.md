# R80 saved-target replay amendment001

Before any replay scores were produced, a schema check found that the archived QE rows omit the `gold_answer` key for `undefined_posterior` cases; numeric QEs include it. The replay reader now records absent undefined answers as `None`, matching the outcome semantics already present in the saved verification ledger. This change does not alter prediction text, solver behavior, thresholds, seed set, target split or comparison. The initial replay stopped at this input-schema error and produced no result artifact.
