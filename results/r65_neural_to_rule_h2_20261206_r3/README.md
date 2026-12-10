# R65 v3 query-marked teacher — development H2 results

**Development audit: PASS. Confirmation data audit: PASS. Independent outcome replay: PASS. Independent memory audit: PASS. H2 confirmation: PASS.** The v3 data were generated only after preregistration commit `d4f6e72`. V3 tests teacher adequacy with query-conditioned endpoint markers; this is bounded H2 evidence only; it does not test language extraction, H1, H3, or historical causes. V2 is closed and was not reused.

## Data and independent audit

| Split | Graph clusters | Entities / graph | Queries | TRUE / FALSE | Fact edges / graph |
|---|---:|---:|---:|---:|---:|
| Train | 6,000 | 16–22 (even) | 48,000 | 24,000 / 24,000 | 40–52 |
| Development | 1,200 | 24–38 (even) | 9,600 | 4,800 / 4,800 | 56–84 |

The independent auditor reports zero errors. It checks exact `2N+8` unique facts, all 16 ordered body-relation pairs and four balanced heads, one positive/negative query for each derived relation per cluster, labels against an independent one-step closure, split entity isolation, fresh v3 entity namespace, seeded generation, and source/data hashes. Training positive-path multiplicity is 1–4 (mean 1.051); development is 1–3 (mean 1.033). Confirmation data were not generated.

The train and development files, oracle diagnostic table, config, generator, auditor and protocol snapshot are immutable for this run. The oracle table is only for the auditor/ideal diagnostic; trainer inputs are train/dev only. Data audit passed before any teacher fitting.

## Reproduction

```bash
python experiments/r65_neural_to_rule/generate_data_v3.py \
  --stage development \
  --output results/r65_neural_to_rule_h2_20261206_r3/data
python scripts/verify_r65_data_v3.py \
  --data-dir results/r65_neural_to_rule_h2_20261206_r3/data \
  --report results/r65_neural_to_rule_h2_20261206_r3/data_audit.json
```

## Teacher adequacy and development H2 result

The fixed query-marked R-GCN trained for 701.614 s total on CPU, one thread, PyTorch 2.6.0+cpu, Python 3.12.14, on Linux 6.18.64 / x86_64, AMD EPYC 9V74 (5 visible vCPUs under KVM). CPU scaling governor/frequency were unavailable and clocks were not pinned. Selected epochs were 41/27/44 (seeds 41/53/67); train query accuracy was 100% for each. Development accuracy was 99.979%, 99.948%, and 99.979%. Per-seed 95% graph-cluster bootstrap intervals were [99.948%, 100.000%], [99.896%, 99.990%], and [99.948%, 100.000%] (10,000 resamples, seed 65321). All teacher seeds pass the registered ≥95% adequacy gate.

Each teacher was queried on 16 minimal two-edge probes (four derived labels per ordered body-relation pair). All three compiled 16-rule tables match the hidden diagnostic table exactly. This is probe agreement; held-out graph performance is scored separately below. On the 1,200-cluster development set, all three extracted-table students and ideal O reach 100% exact query accuracy. Teacher accuracies are 99.979%, 99.948%, and 99.979%. Paired graph-cluster bootstrap 95% intervals for teacher-minus-student accuracy are [-0.052, 0.000] pp, [-0.104, -0.010] pp, and [-0.052, 0.000] pp; all meet the 1 pp retention margin.

Full request timing used batch size 1, three complete passes over 1,200 requests per route and seed. Each request reparses its JSON row. Teacher includes query-graph tensorization, model forward and answer list; student includes edge traversal/join, query checking and answer list. Resident weights/table are excluded from per-request time; warmup and disk/model-loading are excluded. Student/teacher throughput ratios are 14.40×, 14.08× and 15.30× for seeds 41/53/67. Teacher p50/p95 were 1.149/1.426, 1.135/1.336, and 1.171/1.500 ms per cluster. Student p50/p95 were 0.079/0.108, 0.078/0.118, and 0.077/0.100 ms. Throughput was measured in the same process and is implementation-specific; CPU clocks were not pinned and frequency/governor were unavailable, so this does not isolate architecture effects across backends. The 129-byte JSON rule table is smaller than the aggregate three-checkpoint size of 530,469 bytes. Isolated streaming-worker peak RSS, including process start and loading model/table, was 228,316–228,552 KiB for teacher and 9,600 KiB for student (about 23.8× lower). Shared-process peak RSS for the combined evaluation was 284,116 KiB and is not route-specific. Energy was not measured. Offline teacher training took 701.614 s; rule extraction used 16 two-edge probes per seed, each with four candidate consequent queries (64 per seed; 192 total), but its wall-clock duration was not measured. Evaluation shared-process peak RSS is not route-specific.

Independent replay recomputed 28,800 predictions with zero mismatches and validated extracted tables, bootstrap intervals, timing summaries and oracle outcomes. V3 passes the frozen development H2 gates. This v2-to-v3 comparison is not a controlled ablation: the task version, seeds, and data were all changed along with query marking. It supports query-conditioned representation as a plausible fix for this teacher, but does not prove why v2 underfit or explain any historical system failure. Confirmation now independently passes on 4,800 fresh clusters / 38,400 queries: teachers score 99.945–99.964%, extracted-rule students and O score 100%; student throughput is 12.08–12.58× teacher and isolated worker RSS is 9,600 KiB vs 224,616–224,880 KiB. The detailed result is in `confirmation/README.md`. No language extraction, H1, H3, natural-data, or historical-cause claim follows. See `evaluation/`, `teacher/`, `extraction/`, `memory/`, and `IMPLEMENTATION_NOTES.md` for raw outputs, timing/memory samples, bootstrap draws, checkpoints, probe logits, verifier history, and reproduction commands.

## Interpretation and next work

R65 H2 is confirmed for this synthetic one-step relation-composition task. The result does not test natural-language extraction, H1, a simple MLP H3 comparator, recursion/deeper proofs, or historical failure causes. V2-to-v3 is not a controlled ablation. R66b has since completed a separately registered fixed-program scale screen and passed all 18 frozen seed-size cells; it did not reopen v3 development or confirmation. R67 now preregisters a multi-program transfer study; see [R66b report](../r66b_r65_transfer_scale_20261206_r1/REPORT.md) and [R67 protocol](../../research/R67_MULTI_PROGRAM_H2_PREREGISTRATION.md). The overall Legacy Architecture Revival goal remains active.
