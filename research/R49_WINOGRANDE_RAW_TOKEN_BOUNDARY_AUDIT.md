# R49 WinoGrande raw-token boundary audit

Status: **PREREGISTERED AGGREGATE-ONLY TRAIN DIAGNOSTIC.** R44–R48 outputs and gates remain unchanged. R48 found 579 sequence-only spans whose isolated source slice tokenizes to the option but has no full-sentence raw-token match.

## H/T/D/C/U

- **H:** Most R48 sequence-only spans lie inside a larger raw lexical token (e.g., a parser token split), explaining why slicing the interval creates an artificial exact token boundary. Raw-only spans will correspondingly show differing parser-token owner counts.
- **T:** Fetch only `train_debiased.jsonl`, ignore labels/answers, use the pinned parser. For every sequence-only character interval, compare against whole-sentence regex-token intervals and classify overlap as: exact boundary (should be absent by construction), contained inside one larger token, partial overlap with one token, overlap across multiple tokens, or no overlap. For raw-only spans, count overlapping spaCy tokens and lexical subtoken pieces. Aggregate by option token length. Save only counters and hashes.
- **D:** Boundary explanation is supported only if categories account for all 583 sequence-only intervals and isolate the 579 R48 exact-slice/no-raw-match cases. Otherwise keep cause unresolved. No graph acceptance or accuracy gate.
- **C:** Even if the raw token contains the span, the embedded substring may or may not be a valid option mention in context; this is a matcher mechanics audit, not semantic adjudication.
- **U:** Unicode offsets, punctuation, repeated strings, token overlap definitions and sentence-internal punctuation may create mixed categories.

## Procedure

Runner: `scripts/audit_winogrande_raw_token_boundary.py`. Commit before parsing. Require exact source SHA and parser/model pins; retain aggregate-only output. No dev/test access or changes to R44/R45 criteria.
