# R61 FAUSTUS-style relation-transfer cycle

**Status: ACTIVE; H1 PASS; H2 development FAIL; H3 PASS_NARROW_SYNTHETIC_TASK.** This generated task family tests (H1) learned MiniLM features versus a frozen cue extractor under one typed-path executor, (H2) an attention-free sparse student versus the MiniLM teacher end to end, and (H3) classical typed-path inference versus an R-GCN on identical gold typed graphs. Synthetic examples do not establish open-domain language performance or explain historical failures.

## Data audit

The initial development-only release contained 6,000 train stories / 36,011 facts / 12,000 path queries and 600 development stories / 3,608 facts / 1,200 queries. Relations are balanced within the frozen 3 percentage point bound. Template IDs are disjoint by split; entities are fresh; exact normalized overlap against the R18/R19 template manifests is zero. Independent audit: `data_audit_dev.json` (`PASS_R61_DATA_AUDIT`). That pre-confirmation data-audit state is historical; confirmation is now sealed, audited, and scored for H1/H3.

## H2 attempt history

- [Attempt 001](h2_dev_attempt_001/README.md): **INVALID_IMPLEMENTATION_NO_METRICS**. A missing soft-fit timer variable raised `NameError` while writing the seed summary after feature construction and initial fitting. No model artifacts, predictions, or metrics were persisted. It is not an H2 failure or success.
- Attempt 002 uses the corrected runner from commit `61b70f38e83e248471a8aacbbe5ae6a85b0fd513` and an integrity-bound feature cache under `/tmp/r61_h2_features_r1`. H1/H2 metrics and the corrected v2 independent replay are archived. H1 clears development adequacy; H2 fails its student retention gate. H3 development adequacy and its independent replay are also archived. These are development screens, not confirmation findings.

## Frozen protocol and environment

See [R61 protocol](../../research/R61_FAUSTUS_R18_LIGHTWEIGHT_TRANSFER_PLAN.md) and [runner instructions](../../experiments/r61_faustus_transfer/README.md). The data audit manifest pins the generator, data, and templates. H1/H2/H3 decisions remain separate, and confirmation requires a passed development gate plus committed scorer/protocol hashes.

## Separate development outcomes

- **H1 adequacy PASS:** teacher answer accuracy 97.75% clears the frozen 95% floor; exact-cue A is 57.42% (40.33 pp lower) on the fresh development templates. H1 confirmation PASS: B=99.45%, A=51.325%, O=100%; +48.125 pp (95% cluster CI +47.75 to +48.50).
- **H2 adequacy FAIL:** soft-label sparse student is 72.83%, 24.92 pp below teacher, despite all three optimizations converging. The registered student will not be advanced to confirmation. This does not reject all sparse representations or distillation.
- **H3 confirmation PASS_NARROW_SYNTHETIC_TASK:** both methods are 100%; classical/R-GCN latency ratio 169.29× (95% cluster CI 162.85–175.06); RSS 35.5/261.1 MB; learned bytes 0/988,446. Raw rows and independent replay are preserved. Interpret as one tiny generated one-CPU task.

H1 confirmation and independent replay pass; preserve the split and raw predictions. The next task is a source-grounded candidate audit. The overall goal stays active.

## Confirmation gate

The frozen development gate is [`dev_gate.json`](dev_gate.json): **H1=true, H2=false, H3=true**. Confirmation data are sealed and structurally audited. H3 is scored and independently replayed; H1 is scored and independently replayed. H2 remains excluded. The confirmation scorers and H3 measurement conditions were committed before data generation.

## H3 confirmation result (audited)

**H3_PASS_NARROW_SYNTHETIC_TASK.** Classical typed-path execution and the 4-layer R-GCN both scored 100.0% on the same 4,000 confirmation queries; paired accuracy difference was 0 pp (95% seed-cluster CI [0, 0]). Classical full-route latency was 2.27 µs mean (1.92 median, 3.35 p95), versus 381.67 µs mean for R-GCN, or 169.29× classical speedup (95% cluster CI 162.85–175.06). Single-worker batch-one reciprocal-throughput estimates were 440,424 vs 2,620 queries/s. Fresh-process peak RSS was 35.5 MB vs 261.1 MB; trainable weights were 0 vs 988,446 bytes. Independent replay passes all 12,000 R-GCN seed-query rows and confirms all classical labels.

The computation is deliberately narrow: generated English-like relation assertions, supplied facts and query structure, 4–8 facts, paths 2–4 edges, and one CPU host. The 169× gap is between this native Python executor and a PyTorch CPU R-GCN; backend and representation layout matter. It does not establish general legacy-architecture superiority, natural-language reasoning, or historical failure causes. See `h3_confirmation/analysis.json`, its field-label adjudication, raw timings, and independent audit. H1 confirmation also passes; details follow below.

## H1 confirmation result

**H1_PASS.** On 2,000 fresh stories / 11,975 statements / 4,000 questions, the MiniLM representation plus frozen typed-path executor scores 99.45%; exact-cue A scores 51.325%; O is 100%. B−A is +48.125 pp (20,000-draw seed-cluster bootstrap 95% CI +47.75 to +48.50). Independent replay recomputes encoder features and all B/A/O query predictions: 20,000/20,000 match, no raw text retained. Encoder extraction took 287.98 seconds on one-thread ONNX Runtime CPU. This supports H1 for the frozen generated task only.
