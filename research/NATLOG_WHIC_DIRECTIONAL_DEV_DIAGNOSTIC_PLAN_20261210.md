# WHiC directional-provider development diagnostic plan (2026-12-10)

Status: **POSTHOC DEVELOPMENT DIAGNOSTIC PLAN; TRAIN/DEV ALREADY OPENED; NO TEST ACCESS.** This audit was motivated by the observed train/dev results and the now-reviewed binary-to-direction contract. It is exploratory and cannot be represented as a preregistered H1 run.

## H / T / D / C / U

- **H:** Applying the saved five-seed B/C binary heads to both orientations and using the current static fallback will reduce answerable coverage relative to the direct binary classifiers; some rows may be answered by recovered reverse-direction or static evidence.
- **T:** Rebuild the exact noun/noun dev order under the existing pair-group exclusion and target locator; verify source, cached-feature, model and prediction hashes; reproduce every saved forward decision; derive reverse predictions by swapping the ordered 384-dimensional MiniLM feature halves or by transforming swapped TF-IDF pair documents; apply the current `from_bidirectional_predictions` and static-fallback code. Do not refit, alter thresholds, select seeds, or access any additional data.
- **D:** Integrity passes only if all five B and C forward decisions exactly match `dev_predictions.tsv` and row/hash/count checks match the existing aggregate. Report directional statuses, abstentions, full-denominator accuracy with abstentions incorrect, and covered-only accuracy; no scientific pass criterion is defined. A mismatch invalidates the diagnostic and is archived.
- **C:** This is posthoc reuse of one dev set and its labels are WordNet-derived, not independent human gold. Both-direction application may be miscalibrated. The static fallback is all-senses WordNet and does not resolve example-selected sense. Any result remains conditional on this fixed split and existing fit.
- **U:** This is a lexical-provider UP-query diagnostic only. WHiC does not provide premise/hypothesis sentence pairs, so this does not execute parser/alignment/scope/composition over benchmark sentences. It is not H1/H2/H3, not a test result, and not evidence of efficiency or historical cause.

## Frozen diagnostic rule

For each existing B/C seed and row, use the model's fixed 0.5 decisions on the forward pair and reversed pair. Forward-only positive becomes `LEFT_ENTAILS_RIGHT`; reverse-only positive becomes `RIGHT_ENTAILS_LEFT`; both-positive is ambiguous; neither-positive invokes `ParsedNounOnlyStaticProvider` on the same two contexts. In this UP lexical query, left entailment/equivalence is an answerable positive and right entailment is an answerable negative. `NO_RELATION`, OOV, ambiguity, or unsupported static evidence is an abstention, scored incorrect in the all-row accuracy. This follows the existing `execute_pair` fail-closed semantics rather than relabeling absence as NatLog `#`/`|`.

No model fit, threshold/seed choice, development tuning, code behavior change, new source row, WHiC test, or FraCaS data is in scope. Store only aggregate rows, integrity hashes, and resource metadata in Git; do not persist item IDs or payload text.
