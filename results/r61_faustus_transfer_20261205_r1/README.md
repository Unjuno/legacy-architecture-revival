# R61 FAUSTUS-style relation-transfer cycle

**Status: ACTIVE; development screens in progress. No H1/H2/H3 finding yet.** This generated task family tests (H1) learned MiniLM features versus a frozen cue extractor under one typed-path executor, (H2) an attention-free sparse student versus the MiniLM teacher end to end, and (H3) classical typed-path inference versus an R-GCN on identical gold typed graphs. Synthetic examples do not establish open-domain language performance or explain historical failures.

## Data audit

The development-only release contains 6,000 train stories / 36,011 facts / 12,000 path queries and 600 development stories / 3,608 facts / 1,200 queries. Relations are balanced within the frozen 3 percentage point bound. Template IDs are disjoint by split; entities are fresh; exact normalized overlap against the R18/R19 template manifests is zero. Independent audit: `data_audit_dev.json` (`PASS_R61_DATA_AUDIT`). Confirmation examples have not been generated or accessed.

## H2 attempt history

- [Attempt 001](h2_dev_attempt_001/README.md): **INVALID_IMPLEMENTATION_NO_METRICS**. A missing soft-fit timer variable raised `NameError` while writing the seed summary after feature construction and initial fitting. No model artifacts, predictions, or metrics were persisted. It is not an H2 failure or success.
- Attempt 002 uses the corrected runner from commit `61b70f38e83e248471a8aacbbe5ae6a85b0fd513`, writes an integrity-bound feature cache under `/tmp/r61_h2_features_r1`, and uses only train/development data. Results and independent audit will be added after completion; no attempt is considered a scientific result until independently replayed.

## Frozen protocol and environment

See [R61 protocol](../../research/R61_FAUSTUS_R18_LIGHTWEIGHT_TRANSFER_PLAN.md) and [runner instructions](../../experiments/r61_faustus_transfer/README.md). The data audit manifest pins the generator, data, and templates. H1/H2/H3 decisions remain separate, and confirmation requires a passed development gate plus committed scorer/protocol hashes.
