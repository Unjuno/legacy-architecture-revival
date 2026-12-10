# R89 amendment 002: unmatched-source query diagnosis

Date: 2026-12-07. Status: **diagnostic preflight only; no semantic labels or model results.** Attempt 002's frozen batch lookup found 369/378 exact or punctuation-normalized Tatoeba matches. All 369 are unique, approved, attributed to an owner, and declare CC BY 2.0 FR. Nine queries returned zero matches; the overall rights gate therefore remains `UNCERTAIN_OR_FAIL`.

## H, T, D, C, U

**H:** The nine missing mappings are retrieval false negatives caused by multi-phrase OR query syntax/interaction or batch truncation, rather than absent/currently unavailable source records.

**T:** Take only the nine SHA-256 hashes with zero matches from attempt 002, locate their corresponding `# text` strings in the pinned licensed file locally, and query the official Tatoeba API one sentence per request using the same language, exact-phrase syntax, result limit and existing strict/punctuation normalization. Retain only public ID, license, owner, approval flag, and match mode; exclude text and labels. No stemming, semantic similarity, fuzzy matching, manual attribution, or data-driven model work.

**D:** If any of the nine yields one unique approved source with owner and CC BY 2.0 FR or CC0 1.0, classify it as a batch-search false negative and update its metadata. If any remain zero-match, ambiguous, unapproved, unlicensed, or unattributed, leave it unresolved and mark the full corpus `FAIL_OR_UNCERTAIN` for rights completeness. The verified 369-row subset may be considered only under a separately recorded rights-based row eligibility rule and a new split protocol; it does not retroactively turn the full 378-row corpus into a pass.

**C:** The corpus may contain text changed since the Tatoeba snapshot, deleted sentences, source data outside Tatoeba, or punctuation/text normalization not covered by the frozen rules. The exact per-sentence source license at the time of annotation may differ from the current license.

**U:** Batch query mode found 369 unique IDs from 378 unique sentence strings; all found IDs were CC BY 2.0 FR, had owners, and were approved. Match mode was punctuation-insensitive for 364 and strict-normalized for five. No multiple-ID ambiguity or truncated API response occurred. A preregistered single-query diagnosis recovered two of the nine; both map uniquely to approved, attributed CC BY 2.0 FR Tatoeba records. Seven remain with zero results. The combined result verifies 371 unique mappings among 378 records, with no duplicate Tatoeba IDs; full-corpus D remains `UNCERTAIN_OR_FAIL`. The detailed hash-only report is [attempt 002](../results/up_gold_sentence_provenance_preflight_20261207_attempt002/README.md); raw text is not stored in its results.

## Stop boundary

This amendment diagnoses API retrieval only. It does not authorize role-label inspection, partitioning, fitting, confirmation, or claims of gold annotation quality. The full file did not pass. Any consideration of the 371-row subset requires a separately frozen rights-based filter, source-family grouping and independent split audit, label-blind schema audit, and baseline-adequacy plan. Do not use the seven unmatched rows absent recovered rights evidence.
