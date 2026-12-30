# R82 budgeted H1 preregistration amendment 001 — fresh surface forms

Registered after implementation mechanics and the first clean source-bound resource preflight, but before any new task data generation, model fitting, or predictions. It supersedes only the alias bank and language templates in the base R82 budgeted preregistration. All other workload, model, seed, stopping, and adequacy criteria remain frozen.

## Reason for amendment

A metadata-only audit found that the saved R82 attempt002 data manifest's `builder_sha256` exactly matches the repository's legacy R82 development builder. That builder contains the same alias bank and fit/development templates cited for reuse by the budgeted plan. Therefore those surface forms were instantiated in the completed attempt002. Reusing them would violate the intended fresh-input condition. This finding used only the saved manifest's source hash and split-seed metadata plus the tracked builder source; old rows, labels, predictions, and checkpoints were not opened.

## Replacement alias bank

Use the following fixed role banks. Fit networks sample only positions 0–3 within each role. Development retains the registered even-role seen-alias / odd-role held-out-alias mapping, using the registered network ordinal indexing rule.

```text
("cobalt", "amber", "ivory", "scarlet", "indigo", "silver", "bronze", "crimson")
("puffin", "gecko", "lemur", "walrus", "lynx", "marmot", "stoat", "ibis")
("spatula", "colander", "teapot", "skillet", "napkin", "saucer", "ladle", "whisk")
("breeze", "drizzle", "hailstone", "monsoon", "frost", "sunshine", "rainbow", "tempest")
```

The new bank was compared against the aliases recorded in the saved attempt002 manifest; the sets are disjoint. Each replacement template tuple was also compared exactly against the legacy builder tuple; all four intersections are empty. The implementation's pre-data tokenizer check must confirm that each alias is non-unknown and round-trips exactly under the pinned tokenizer before generation is permitted.

## Replacement language templates

```text
FIT_CPT_TEMPLATES = (
    "Assign the chance {child} = true as {p} if {conditions}.",
    "For the parent setting {conditions}, {child} is true with likelihood {p}.",
    "The CPT entry for true {child} under {conditions} is {p}.",
    "Given {conditions}, set the probability of {child} being true to {p}.",
    "With parents {conditions}, P({child}=true) equals {p}.",
    "The true outcome of {child} has weight {p} under {conditions}.",
    "Use {p} for the true state of {child} when {conditions}.",
    "Parent values {conditions} imply a true probability {p} for {child}.",
)
DEV_CPT_TEMPLATES = (
    "For parent values {conditions}, the true probability of {child} is {p}.",
    "Under {conditions}, assign {child} a likelihood of {p} for its true state.",
)
FIT_Q_TEMPLATES = (
    "From {evidence}, estimate the posterior that {query} is true.",
    "After observing {evidence}, return the probability of true {query}.",
    "Compute Pr({query}=true | {evidence}).",
    "Observations {evidence}; how likely is {query} true?",
    "What is P({query}=true) conditioned on {evidence}?",
    "Determine the posterior for true {query} using {evidence}.",
    "Estimate the chance that {query} is true given observations {evidence}.",
    "Find the conditional probability of {query} being true given {evidence}.",
)
DEV_Q_TEMPLATES = (
    "Using observations {evidence}, provide P({query}=true).",
    "Given evidence values {evidence}, report whether and how likely {query} is true.",
)
```

## What does not change

Fit network seeds remain `8200–8208` with 200 QEs each. Development seeds remain `9300–9315` with 64 QEs each and 1,024 QEs total. Model seeds remain `{101,113,127}`; model snapshot, two epochs, A/B/O semantics, 95% B solver-validity gate, 50% B accuracy gate, +5 pp paired-mean gate, and 32,000 process CPU-second cap with 15% margin remain unchanged. Confirmation remains unsupported. Any resource profile produced before this amendment is retained as historical evidence for the superseded surface-form variant and does not authorize data generation for the amended variant.
