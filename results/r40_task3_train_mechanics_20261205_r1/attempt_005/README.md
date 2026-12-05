# Attempt 005: pre-normalization archive

Preserves the train-only mechanics result before correcting a canonical-event discrepancy found during spaCy parser feasibility work. The A lexical parser discarded the explicit `there` marker in `put down ... there`, while B retained it. Q happened to resolve both to the actor's current location, so predictions were unchanged; event tuple equality was not correct. Do not use this attempt as the finalized representation audit.
