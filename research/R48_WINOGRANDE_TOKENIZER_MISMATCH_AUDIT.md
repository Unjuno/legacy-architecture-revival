# R48 WinoGrande tokenizer mismatch audit

Status: **PREREGISTERED TRAIN-ONLY AGGREGATE DIAGNOSTIC.** R44–R47 results remain unchanged. R47 localized most span disagreement to one-token options but did not identify the mechanism.

## H/T/D/C/U

- **H:** Most R47 sequence-only spans arise when lexical extraction over spaCy token surfaces differs from lexical tokenization of the corresponding source substring (for example split/joined surface tokens or punctuation/Unicode boundaries); exact-boundary mapping errors are rare.
- **T:** Fetch only official `train_debiased.jsonl`, ignore answers/labels, parse with pinned spaCy/model. For each R44 spaCy-token-sequence occurrence, derive its character interval and compare (i) lexical tokens from the covered source substring, (ii) expected option tokens, and (iii) R45 raw occurrence intervals. Aggregate only: exact source-token agreement, token-count mismatch, token-sequence mismatch, raw occurrence at another interval, token-owner multiplicity, and option-length strata. Run equivalent aggregate for raw-only spans. Retain no text, IDs, substrings or row-level details.
- **D:** Root-cause localization is adequate only if all sequence-only/raw-only intervals are accounted for by the frozen categories and the aggregate reproduces R47 totals. Otherwise label cause unresolved; do not change matching semantics or candidate gate.
- **C:** Aggregate token-pattern categories can reveal the mechanics of the mismatch but cannot establish which occurrence is semantically intended or whether any syntactic path supports the correct answer.
- **U:** Overlapping/repeated mentions, punctuation normalization, apostrophe handling, words split across parser tokens, sentence boundaries, and interval collisions.

## Procedure

Runner: `scripts/audit_winogrande_tokenizer_mismatch.py`. Commit this protocol and runner before parsing. Require the exact train member digest and parser/model pins. This is not an accuracy, H1/H2/H3, or dev-access gate.
