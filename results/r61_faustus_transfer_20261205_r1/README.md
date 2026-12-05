# R61 FAUSTUS-style relation-transfer cycle

**Status: ACTIVE; H1/H3 pass development adequacy, H2 fails development adequacy; all confirmation adjudication and efficiency metrics are NOT_RUN.** This generated task family tests (H1) learned MiniLM features versus a frozen cue extractor under one typed-path executor, (H2) an attention-free sparse student versus the MiniLM teacher end to end, and (H3) classical typed-path inference versus an R-GCN on identical gold typed graphs. Synthetic examples do not establish open-domain language performance or explain historical failures.

## Data audit

The development-only release contains 6,000 train stories / 36,011 facts / 12,000 path queries and 600 development stories / 3,608 facts / 1,200 queries. Relations are balanced within the frozen 3 percentage point bound. Template IDs are disjoint by split; entities are fresh; exact normalized overlap against the R18/R19 template manifests is zero. Independent audit: `data_audit_dev.json` (`PASS_R61_DATA_AUDIT`). Confirmation examples have not been generated or accessed.

## H2 attempt history

- [Attempt 001](h2_dev_attempt_001/README.md): **INVALID_IMPLEMENTATION_NO_METRICS**. A missing soft-fit timer variable raised `NameError` while writing the seed summary after feature construction and initial fitting. No model artifacts, predictions, or metrics were persisted. It is not an H2 failure or success.
- Attempt 002 uses the corrected runner from commit `61b70f38e83e248471a8aacbbe5ae6a85b0fd513` and an integrity-bound feature cache under `/tmp/r61_h2_features_r1`. H1/H2 metrics and the corrected v2 independent replay are archived. H1 clears development adequacy; H2 fails its student retention gate. H3 development adequacy and its independent replay are also archived. These are development screens, not confirmation findings.

## Frozen protocol and environment

See [R61 protocol](../../research/R61_FAUSTUS_R18_LIGHTWEIGHT_TRANSFER_PLAN.md) and [runner instructions](../../experiments/r61_faustus_transfer/README.md). The data audit manifest pins the generator, data, and templates. H1/H2/H3 decisions remain separate, and confirmation requires a passed development gate plus committed scorer/protocol hashes.

## Separate development outcomes

- **H1 adequacy PASS:** teacher answer accuracy 97.75% clears the frozen 95% floor; exact-cue A is 57.42% (40.33 pp lower) on the fresh development templates. H1 final confirmation decision remains NOT_RUN.
- **H2 adequacy FAIL:** soft-label sparse student is 72.83%, 24.92 pp below teacher, despite all three optimizations converging. The registered student will not be advanced to confirmation. This does not reject all sparse representations or distillation.
- **H3 adequacy PASS:** R-GCN is 100% for all three seeds and passes the frozen early-stop conditions. This does not establish classical efficiency; confirmation accuracy and full-path runtime/RSS are NOT_RUN.

The next action is to commit separate H1/H3 confirmation scorers and the full-path timing/statistical protocol before generating the 2,000-story confirmation split.

## Confirmation gate

The frozen development gate is [`dev_gate.json`](dev_gate.json): **H1=true, H2=false, H3=true**. H1/H3 confirmation is allowed only after scorer code was fixed and committed; H2 is excluded. At this point no confirmation file has been created. The protocol addendum fixes both scorers, 100 warm-up queries, three timing passes, per-query timing boundaries, byte/RSS measurement, bootstrap statistic and seeds. See `research/R61_FAUSTUS_R18_LIGHTWEIGHT_TRANSFER_PLAN.md`.
