# WHiC H1 target-location amendment001

Date: 2026-12-10. Filed after train/dev-only parser diagnostics and **before any model fit or test access**. Status: **EXPLORATORY DEVELOPMENT RULE; NOT CONFIRMATORY.**

## Evidence and decision

Under the predeclared exact unique whitespace-token rule, common A/B/C eligibility was 11,475 train and 1,217 dev rows after removing the one overlapping lexical-pair group. An aggregate parser diagnostic on the same pinned train/dev files (labels not used) found a unique surface-or-lemma target in 15,623 train and 1,684 dev rows. A unique lemma match recovers 4,148 train and 467 dev rows; repeated or absent lemma matches remain unsupported. The diagnostic emitted no text, words or row IDs. Because the source supplies a target word type and a usage context but no mention offsets, the unique parser lemma is a defensible locator for inflected forms, while any repeated match remains ambiguous. This choice is based on train/dev aggregation and therefore makes the resulting screen exploratory.

## Frozen target locator

For each `(context, stored_target)` pair, using spaCy `en_core_web_sm` 3.8.0:

1. If exactly one token has exact `token.text == stored_target`, use its character span and parsed POS/lemma.
2. If more than one exact surface token matches, abstain; do not fall through to lemma matching.
3. If no exact surface token matches, select only if exactly one token has `token.lemma_.casefold() == stored_target.casefold()`; use that token's character span, POS and lemma.
4. Multiple lemma matches or no match abstain.

Apply this same eligibility rule before fitting/scoring all A/B/C arms. Keep the original context text unchanged for TF-IDF and MiniLM. A uses the selected token's parsed lemma and is supported only when its POS is `NOUN`. B pools MiniLM subwords overlapping the selected token span. C keeps its fixed `[TARGET]`-marked ordered context-pair representation. On the sealed test, keep the all-row denominator; any missing/repeated target or model failure is incorrect and separately reported. No policy change after test access.

## H / T / D / C / U

- **H:** Unique parser-lemma alignment recovers inflected target mentions while preserving an exact-match preference and abstaining on repeated mentions.
- **T:** Reproduce the registered train/dev aggregate eligibility totals above; implement the exact fallback hierarchy; then use the eligible train rows and fixed dev rows only under a separate fit preregistration. Keep test unaccessed until code, coefficients, seeds and metrics are frozen.
- **D:** The target-locator implementation gate passes only if exact-match precedence, unique lemma fallback, repeated/missing rejection, offsets, POS, and the exact train/dev eligible counts are verified. These are not accuracy criteria.
- **C:** spaCy lemmas may be wrong; a lemma match might refer to a different lexical item or mention, and the aggregate study did not manually inspect any case. Same-parser selection favors A's noun routing. No human annotation validates this alignment.
- **U:** No H1 score, semantic adequacy, test leakage, external validity, H2/H3, efficiency, or historical-cause evidence. This is an exploratory preprocessing choice to be independently confirmed on a new dataset before broad claims.

Overall project remains **ACTIVE / NOT COMPLETE**.
