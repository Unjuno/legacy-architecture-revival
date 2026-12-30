# R32 one-time H1 public-test result (R2)

## Decision

**H1_PASS_PUBLIC_TEST, independently replayed.** On the frozen 13,653 ordered entity pairs from 454 public test rows (452 sentence clusters), MiniLM-feature HDC (B) has micro-F1 **3.261%**, versus **0.982%** for lexical HDC (A). B−A is **+2.279 percentage points**; paired sentence-cluster bootstrap (10,000 resamples, seed 3202512) 95% CI **[+2.033, +2.546] pp**. B exact-set accuracy is 36.93%; A is 0%.

This supports a relative representation benefit for this fixed HDC mechanism and this test. It does not establish adequate application accuracy: 3.26% micro-F1 is low. The OOF train signal was in the same direction (+2.38 pp) but also weak in absolute terms.

## Scope and costs

This is a public split, not a hidden blind test. The task assumes gold entities and scores all ordered pairs; it does not measure entity recognition or end-to-end relation extraction. Dev labels were not used; only sentence fingerprints were checked for overlap. The test was opened once, only for this frozen A/B H1 comparison. H2 and H3 are `NOT_RUN`.

On this CPU host, test MiniLM tokenization took 1.15 s and encoding 342.83 s; total evaluator time was 359.88 s and peak RSS 594,340 KiB. These figures include only the measured test evaluation path, not offline training/knowledge extraction; train-path runtime/timing/RSS were not saved. Since B still requires MiniLM at inference, this does not test lightweight deployment or end-to-end efficiency.

The test source SHA-256 was pinned before parsing. `independent_audit.json` independently reproduces all 13,653 gold/prediction rows, all 10,000 bootstrap draws, and the H1 decision. Runner and verifier, source manifests, model artifacts, and raw predictions are preserved. No test tuning is permitted.

## Reproduction

Use the commands in [R32 experiment instructions](../../../experiments/r32_fire/README.md) with the exact pinned data/model and lock file. Raw outputs are `test_result.json` and `independent_audit.json`.

## Research interpretation

H1 is supported here; H2 and H3 are not tested. This result neither meets the project's practical accuracy/efficiency criteria nor identifies why the original FIRE system performed as it did. Continue the program on a fresh registered task: prioritize adequate semantic reasoning coverage and evaluate full path, distillation/structural transfer, and matched small-neural baselines separately. Overall goal remains active.
