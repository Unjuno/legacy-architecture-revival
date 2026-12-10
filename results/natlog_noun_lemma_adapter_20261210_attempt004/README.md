# Static noun lemma and target span adapter attempt004

Date: 2026-12-10. Status: **PASS_NOUN_LEMMA_ADAPTER_MECHANICS**.

The pinned spaCy model passes the amended exact-surface/unique-lemma target locator on authored fixtures: plural `dogs` is found by lemma `dog`; a unique exact surface token takes precedence over another same-lemma inflection; repeated surface matches are rejected; and the MiniLM span points to the actual inflected token characters. The static WordNet route uses the selected noun token's lemma, while a VERB target abstains without querying the lexical spy. Training-only scikit-learn imports are lazy, so A can run in the dedicated spaCy environment without the ML library.

These checks establish only two authored parser cases and interface mechanics. They do not validate the parser or target alignment across WHiC. No dataset row, WordNet database, model weight, or model fit was used. Raw output is checksummed in `SHA256SUMS`.
