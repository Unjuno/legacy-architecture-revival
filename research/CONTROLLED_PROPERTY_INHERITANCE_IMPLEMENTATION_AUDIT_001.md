# Controlled property-inheritance implementation audit 001

Date: 2026-12-08. Scope: pre-data review of the planned H1 BIO extraction path. No registered examples, labels, or model outputs were accessed.

## Finding

The existing profile helper `decode_bio_fact()` joins token spellings to reconstruct entity/category/value strings. That is suitable for the profile's synthetic lexical tokens, but it does not satisfy the frozen H1 serving contract for MiniLM fast-tokenizer offsets: subword spellings may include tokenizer markers, and padding/special tokens can have zero-width offsets. Calling the helper on model token IDs or subword display strings would not provide a justified raw-text-to-graph path.

`runtime.decode_bio_fact_offsets()` now uses original character offsets to slice symbols from the raw fact text. It rejects malformed BIO transitions, typed special/padding tokens, nonmonotonic/overlapping/out-of-range offsets, non-whitespace gaps inside spans, invalid typed surfaces, repeated or unsupported entity types, and spans not yielding exactly one registered two-argument relation. This keeps the H1 runtime text path strict and makes the decoding boundary explicit.

## Mechanics evidence

The hand-authored offset fixture uses split subword-like chunks for both supported relation types and special/padding offsets. It also checks rejection of continuation-without-begin, a typed special token, and an out-of-range offset. It passes as `PASS_MECHANICS_ONLY`; see [result archive](../results/controlled_property_offset_bio_mechanics_20261208_r1/README.md).

The pinned MiniLM `BertTokenizerFast` was then loaded locally at the registered revision, with no model weights. All eight frozen fact templates across train/development/confirmation and both relations were tokenized, their character offsets aligned to BIO tags, and decoded back to the exact typed triples. The tokenizer and config files match their pinned Hub Git blob IDs. This is `PASS_PINNED_TOKENIZER_OFFLINE_MECHANICS_ONLY`; see [tokenizer archive](../results/controlled_property_pinned_tokenizer_offsets_20261208_r1/README.md).

## Limits and next source audit

These fixtures do not invoke MiniLM weights, a trained BIO head, or registered facts. They do not establish extraction accuracy or H1. Before data generation, the integrated runner must source-audit offset-to-tag alignment on real rows, special-token masking, token-label training loss masking, strict decode-to-triple conversion, route completeness, and full-path timing. The independent result replay must additionally audit extracted triples or preserve enough prediction-level records to recompute triple precision/recall and graph exact match. Registered data generation remains gated.
