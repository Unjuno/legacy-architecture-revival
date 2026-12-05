# R61 FAUSTUS-style relation-transfer cycle

**Status: ACTIVE; H3 confirmation PASS_NARROW_SYNTHETIC_TASK; H1 confirmation is in progress; H2 development FAIL.** This generated task family tests (H1) learned MiniLM features versus a frozen cue extractor under one typed-path executor, (H2) an attention-free sparse student versus the MiniLM teacher end to end, and (H3) classical typed-path inference versus an R-GCN on identical gold typed graphs. Synthetic examples do not establish open-domain language performance or explain historical failures.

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
- **H3 confirmation PASS_NARROW_SYNTHETIC_TASK:** both methods are 100%; classical/R-GCN latency ratio 169.29× (95% cluster CI 162.85–175.06); RSS 35.5/261.1 MB; learned bytes 0/988,446. Raw rows and independent replay are preserved. Interpret as one tiny generated one-CPU task.

H1 confirmation scoring is running; once its independent replay completes, preserve the split and all raw predictions/timings and continue to the next selected research task. The overall goal stays active.

## Confirmation gate

The frozen development gate is [`dev_gate.json`](dev_gate.json): **H1=true, H2=false, H3=true**. Confirmation data are sealed and structurally audited. H3 is scored and independently replayed; H1 teacher scoring is underway. H2 remains excluded. The confirmation scorers and H3 measurement conditions were committed before data generation.

## H3 confirmation result (audited; H1 pending)

**H3_PASS_NARROW_SYNTHETIC_TASK.** Classical typed-path execution and the 4-layer R-GCN both scored 100.0% on the same 4,000 confirmation queries; paired accuracy difference was 0 pp (95% seed-cluster CI [0, 0]). Classical full-route latency was 2.27 µs mean (1.92 median, 3.35 p95), versus 381.67 µs mean for R-GCN, or 169.29× classical speedup (95% cluster CI 162.85–175.06). Single-worker batch-one reciprocal-throughput estimates were 440,424 vs 2,620 queries/s. Fresh-process peak RSS was 35.5 MB vs 261.1 MB; trainable weights were 0 vs 988,446 bytes. Independent replay passes all 12,000 R-GCN seed-query rows and confirms all classical labels.

The computation is deliberately narrow: generated English-like relation assertions, supplied facts and query structure, 4–8 facts, paths 2–4 edges, and one CPU host. The 169× gap is between this native Python executor and a PyTorch CPU R-GCN; backend and representation layout matter. It does not establish general legacy-architecture superiority, natural-language reasoning, or historical failure causes. See `h3_confirmation/analysis.json`, its field-label adjudication, raw timings, and independent audit. H1 confirmation scoring is still running; no H1 decision yet.
