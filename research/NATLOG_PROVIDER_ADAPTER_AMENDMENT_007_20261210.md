# NatLog provider adapter amendment 007

Date: 2026-12-10. Filed after the amendment006 noun/lemma fixture observed the expected outputs, but the result aggregator returned `FAIL` because it required `wordnet_lookups: 0` to be the Boolean `True`. The first environment attempt also found a top-level sklearn import in the shared module; that implementation defect was fixed by lazy-loading learning-only dependencies, and the isolated spaCy route now imports successfully. No benchmark payload or WordNet DB was accessed.

## Registered narrow correction

Preserve the amendment006 fixture, parser/model versions, text, targets, expected tags/lemmas, and provider spy. Correct only the pass predicate to require all Boolean checks to be exactly true, parser and model version `3.8.0`, and integer `wordnet_lookups == 0`. Do not change fixture results or implementation logic in this verification attempt.

## H / T / D / C / U

- **H:** The noun lemma adapter routes parsed NOUNs using lemmas, rejects VERBs, and imports without scikit-learn in the dedicated spaCy environment.
- **T:** Re-run the two authored POS/lemma cases with the WordNet spy under the pinned spaCy environment; do not load the WordNet database, sklearn heads, benchmark data, or model weights.
- **D:** Require all previously observed tags, lemmas, spy calls and no-query count to match exactly.
- **C:** This is two parser fixtures, not POS/lemma accuracy or WordNet coverage.
- **U:** No benchmark data, model fit, H1/H2/H3, speed or historical-cause result.

Overall research objective remains **ACTIVE / NOT COMPLETE**.
