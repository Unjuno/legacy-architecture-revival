# WiC frozen execution and result replay audit

Date: 2026-12-10. Scope: exact confirmation code at commit `dc778fe`, test result archive at `30bdedf`, and a separately written row/hash/score/bootstrap replay. This audit uses already opened WiC test data and does not refit, tune, change criteria, or alter the frozen result.

## Independent result replay

`scripts/verify_wic_confirmatory_result.py` independently parses train/dev/test, reconstructs the registered de-duplication and context-overlap filtering, hashes each retained test row, and checks exact row ordering against the frozen row-hash prediction ledger held outside Git. It then recomputes all five seed accuracies and the 10,000-draw hierarchical bootstrap using seed 9171. The replay passes for 1,177 rows, 1,050 target-word clusters, 5,427 filtered training rows and 540 filtered development rows. All four mean accuracies, all four arm intervals, and H1/H3/diagnostic delta intervals agree with the archived aggregate to 1e-12. The output is [independent_replay.json](../results/wic_sense_context_20261210_attempt002/independent_replay.json).

`scripts/analyze_wic_scored_predictions.py` independently verifies 1,177 unique row hashes, all 25 seed/arm prediction inventories, and aggregate-accuracy agreement, then creates descriptive confusion/discordance counts. It reports B made only F predictions for all five seeds (0 true positives and 0 false positives in the pooled 5× test ledger). This helps describe the H1 failure pattern but does not identify why the random-projection/XOR/prototype route collapsed, and it does not change the registered H1 decision.

## Source and measurement review

- A and F use the same deterministic local-window hypervector pair features; only the readout changes. The scorer profiles the complete per-item local token-to-hypervector path plus HDC/MLP readout for warmed batch-1 timing. The H3 speed ratio arithmetic is F median / A median = 0.2982245 / 0.2168235 = 1.3754, below 2.0. Full-test matrix wall time also slightly favors F (0.2653 s vs A 0.2727 s).
- B and D include MiniLM loading, tokenization and inference at deployment. B also performs the seeded 384×10,000 Rademacher projection and HDC readout. Their attention use and approximately 91.6 MB serialized bundle are correctly disclosed; neither is a lightweight inference success.
- The committed pre-test freeze gate binds the fit manifest, archive hash, code hashes, model bundle hashes and checkpoint hashes. The fit manifest records test members unopened. The scorer checks current source hashes and the committed gate before test member access. The fit-to-score gate order was followed.
- H1 and H3 decisions in the archived result match their registered thresholds. The result is a WiC finding only; no historical failure cause follows.

## Measurement gaps and interpretation constraints

The confirmation runner does not fully satisfy every secondary measurement listed in the preregistration. It does not record CPU frequency/clock condition or cold process-start latency. A/F's reported all-row throughput is measured as one full feature matrix, not a strict batch of 32; B/D encode in 64-context batches (32 pairs). A/F per-item warm latency, the H3 primary speed gate, is measured as registered. All arms use timing seed 17 only. The memory result is a per-worker `ru_maxrss` high-water mark; A, D and F all report 569,308 KiB and B 660,668 KiB. The identical A/F ceiling does not demonstrate memory non-inferiority in a useful way. H3 still fails on the registered speed threshold without relying on the memory condition.

The `serialized_model_bytes` measurement is logical deployment state size (packed A prototype bytes; F FP32 parameter bytes), not the exact on-disk artifact size. The saved artifacts are 5,144 bytes for the all-seed compressed HDC prototype archive, 1,282,328 bytes for `F_seed17.pt`, and 100,632 bytes for `D_seed17.pt`; these file sizes are supplemental and do not reverse the memory or speed conclusion. Future HDC/MLP studies should preregister one comparable serialized format and isolate process RSS after model load under identical worker startup conditions.

## Disposition

The archived H1/H3 `FAIL` outcomes are reproducible. This closes only this WiC cycle. Next research priority is to fix the executor measurement gaps before reusing the runner and then evaluate a rights-cleared, semantically diagnostic Natural Logic/FAUSTUS task. Overall objective remains ACTIVE / NOT COMPLETE.
