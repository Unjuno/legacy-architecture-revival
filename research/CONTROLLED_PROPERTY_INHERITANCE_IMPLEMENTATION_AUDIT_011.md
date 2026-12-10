# Controlled Property Inheritance Implementation Audit 011

Date: 2026-12-08  
Scope: raw extraction-output provenance in run-bundle schema v2; synthetic mechanics only.

## Finding and correction

Follow-up review after Audit 010 found that schema v2 did not bind raw triple extraction output to the same independent replay chain as answer predictions and timings. This was consequential for B and C: parser/graph errors are a primary outcome and C's graph is the serving representation. Amendment 016 therefore makes the extraction JSONL and independent extraction replay mandatory artifacts, binds their world and output hashes, and requires the statistics artifact to bind the extraction replay hash. The independent extraction verifier is now a required commit-bound source.

## Verification

Temporary synthetic bundles contain the new artifact/replay pair. A mutation changes raw extraction bytes and refreshes the manifest's byte/hash entry while leaving the independent replay report fixed. The bundle verifier rejects this with `extraction_replay_hash_mismatch`. A complete synthetic bundle still passes. The output is recorded in [the extraction-provenance mechanics archive](../results/controlled_property_extraction_provenance_mechanics_20261208_r1/manifest_mechanics.json).

This is `PASS_MECHANICS_ONLY`; no model output was generated. Independent replay integrity proves that archived triples match the replayed raw strings, not that the route itself produced those strings. The integrated runner remains missing and must preserve unmodified raw outputs, including parse failures. No registered data or H1/H2/H3 outcome exists.

## Next action

Implement the runner behind the already frozen development/confirmation gates, including the pinned model preflight, train-only B/G fitting, raw C/D outputs, full route timing, and all replay artifacts. Then perform a temporary end-to-end smoke and source audit before registered generation.
