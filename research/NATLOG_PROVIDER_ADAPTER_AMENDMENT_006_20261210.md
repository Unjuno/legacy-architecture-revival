# NatLog provider adapter amendment 006

Date: 2026-12-10. Filed after source review of the data-free A adapter and before WHiC payload access.

## Finding and prospective correction

The noun-only static adapter checked the parsed POS but then passed the original surface target to WordNet. Inflected noun targets could therefore be falsely OOV even when their unique parsed lemma exists in WordNet. Preserve exact unique target-token matching and the `NOUN` restriction, but pass the matched spaCy token's lowercase `lemma_` to WordNet for both sides. Do not lemmatize or alter the text supplied to B/C. Ambiguous/missing targets and non-nouns remain unsupported.

## H / T / D / C / U

- **H:** The static provider can use only unique noun target tokens and query WordNet with their parsed lemmas, preserving surface forms for learned providers.
- **T:** On pinned spaCy 3.8.0, use two authored sentences with exact target occurrences: plural `dogs` in a noun position must route lemma `dog`; `dogged` in a verbal position must abstain and must not query WordNet. A spy lexical provider records the arguments. No WordNet file/query, benchmark row, or model is used.
- **D:** Pass only if noun POS and lemma are exact, the non-noun does not reach the lexical provider, and nonunique/missing surface targets still abstain.
- **C:** Two authored parser cases do not establish general morphology, POS accuracy, polysemy handling, or WordNet coverage.
- **U:** No benchmark data, model fit, H1/H2/H3, efficiency or historical-cause result.

Overall research objective remains **ACTIVE / NOT COMPLETE**.
