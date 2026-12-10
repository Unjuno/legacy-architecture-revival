# Controlled Property Inheritance Implementation Audit 015

Date: 2026-12-08
Scope: first actual pinned FLAN-T5 H2 C/D route slice on a generated synthetic mechanics group; not registered H2 evaluation.

## H / T / D / C / U

- **H:** The frozen H2 prompt and five-world sampler can execute route C (one complete-story extraction reused across Q={1,4,16}) and route D (one independent direct call per Q), preserve raw outputs, and pass independent prediction, extraction, and timing replay. Confirmation must be denied before opening its input without H2-eligible development authorization.
- **T:** Generate a complete 100-world seed-11 development small-scale mechanics group; fit no model; run the real pinned FLAN-T5-small on only the frozen five-world sample; independently verify predictions, raw extraction scope, timing component sums, and confirmation denial.
- **D:** Attempt003 returns `PASS_MECHANICS_ONLY`: 5 selected worlds, 210 predictions, 5 C graph extraction records, and 30 timing groups. Prediction/extraction/timing replay and the confirmation-order probe pass. The frozen model/prompt produces 0/105 correct C answers and 0/105 correct D answers. C has 0/120 parsed gold triples and parse failure on all five graph outputs. D has 0/15 well-formed raw answer groups, so its saved predictions are empty and wrong. Raw D output replay detects no mutation. Peak RSS is 771,172 KiB on the measured CPU process. These figures describe one mechanics sample only.
- **C:** The synthetic seed-11 worlds and 5 selected examples are not an independent registered H2 sample. The zero scores may reflect prompt compliance and the deliberately held-out surface/composition distribution; they do not show C/D parity, teacher adequacy, or H2. There are no multi-seed intervals. Q-cell timings reuse C ingestion/compile in each paired cell and must be read as per-condition full-path timings, not summed as three separate extractions.
- **U:** H2 has no registered development result or gate decision. The H2 runner is not yet integrated with A/B/E/G/O, schema-v2 statistics and gate finalization. Confirmatory work remains unauthorized until the complete temporary bundle and resource gate pass.

## Implementation

`scripts/run_controlled_property_h2.py` uses the exact pinned FLAN revision `0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab`; weights, tokenizer, and config are hash-checked against the model preflight. It uses the existing Amendment 003 prompt constants from the forced-decode profile. C generates one graph per sampled KB, strictly compiles with `runtime.parse_triples`, then applies the same marker executor to the first 1/4/16 queries. D separately tokenizes/generates for each Q, preserves raw output text in each corresponding prediction row, and uses the strict exact-line parser. Timings include tokenization, teacher inference, strict decode, ingestion, graph validation, query serving, and output formatting. The output report also preserves prompt digests, token counts, model identity, output hashes, and peak RSS.

The independent prediction verifier now cross-checks raw D text to parsed answers and distinguishes malformed model text from tampered artifacts. The extraction replay enforces route C's sampled-world scope per Amendment 019.

## Preserved attempts

The archive retains the initial launcher import failure (001), a completed runner/replay where the mechanics harness used an incorrect expected-row count (002), and the corrected complete replay (003). The first two are not erased or relabeled as model failures. See [the archive](../results/controlled_property_h2_runner_mechanics_20261208_r1/README.md).

## Next

Integrate C/D into the complete schema-v2 runner and aggregate only registered H2 evaluation after all temporary bundle, resource, and independent-audit gates pass. Do not tune prompts from this mechanics sample or present it as an H2 outcome.
