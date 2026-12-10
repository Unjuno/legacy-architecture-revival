# Source notes

Primary technical source: Princeton WordNet 3.0 Reference Manual, `wndb(5WN)`, sections “Index File Format”, “Data File Format”, and “Sense Numbers”. Official URL: https://wordnet.princeton.edu/documentation/wndb5wn (alias https://wordnet.princeton.edu/node/27). Retrieved through the public page scraper on 2026-12-10 (HTTP 200); direct Python HTTP GET returned 403. The manual specifies index offsets as byte offsets into `data.*`, the pointer tuple fields, `0000` as a semantic relation, and nonzero source/target indices as lexical relations.

Direction/transitivity source: Princeton WordNet, “What is WordNet?”, section “Relations”, https://wordnet.princeton.edu/. It describes hypernymy as super-subordinate/ISA and states it is transitive.

The exact expected pair categories were committed in the preregistration before running the audit. They test selected noun taxonomy expectations only; the result is not a contextual semantic validation.
