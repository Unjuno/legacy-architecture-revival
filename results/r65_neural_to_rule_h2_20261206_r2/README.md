# R65 neural-to-rule H2 — v2 development data audit

**Data audit: PASS. Teacher adequacy: FAIL. R65 H2: `NOT_RUN_TEACHER_INADEQUATE`.** This is a preregistered synthetic graph-to-rule transfer study. It does not test language extraction, H1, H3, or historical failure causes. The frozen teacher gate was applied as written; no student rule extraction was run.

## Audit results

| Split | Graph clusters | Entities/graph | Queries | TRUE / FALSE | Fact edges/graph |
|---|---:|---:|---:|---:|---:|
| Train | 6,000 | 16–22 (even) | 48,000 | 24,000 / 24,000 | 40–52 |
| Development | 1,200 | 24–38 (even) | 9,600 | 4,800 / 4,800 | 56–84 |

The independent v2 audit reports zero errors: all 16 ordered base-relation pairs map to one consequent, with four pairs per derived predicate; every graph has exactly `2N+8` unique base facts; each derived predicate has one positive and one negative query per cluster; every query label matches an independent one-step closure calculation; training and development entity IDs are disjoint. Positive proof multiplicity ranges from 1–4 in train (mean 1.049) and 1–3 in development (mean 1.024). Confirmation data are not generated.

The v2 configuration, generator, auditor, R-GCN, rule runtime, and fixture were committed before generation in `4f5789889facf9007c7b8e323c39fadef234eeae`. The exact protocol text at generation time is archived as `protocol_v2_as_run.md`, pinned by `protocol_provenance.json`. The earlier v1 odd-node data failure is preserved separately and was not reused. `DATA_SHA256SUMS.txt`, `SOURCE_SHA256SUMS.txt`, and `RESULT_SHA256SUMS.txt` hash the dataset, code/configuration and audit outputs; generated file hashes also appear in `data/data_manifest.json` and `data_audit.json`.

## Teacher adequacy result

The three registered 2-layer width-64 R-GCN seeds were trained on v2 train data only, with checkpoint selection by development BCE. Development query accuracy was 78.792%, 79.500%, and 79.250%; corresponding train accuracies were 83.317%, 85.010%, and 85.210%. Selected epochs were 9, 10, and 10; total training wall time was 69.012 seconds on CPU with one thread. Each saved checkpoint is 174,263 bytes. Teacher training is underfit even on train, so the current model is not an adequate H2 teacher.

Supplemental per-seed 95% graph-cluster bootstrap intervals are [77.948%, 79.583%], [78.688%, 80.281%], and [78.438%, 80.042%] (10,000 resamples, seed 65172). These intervals are descriptive and do not alter the frozen ≥95% adequacy gate. Independent output replay recomputed all 28,800 development query logits/predictions with zero mismatches. As preregistered, H2 is `NOT_RUN_TEACHER_INADEQUATE`: no teacher-derived rule table, student score, runtime speed, student memory, or H2 retention comparison exists. Confirmation remains sealed. Peak RSS, energy, and serving latency were not measured.

The likely limitation is representational: the frozen teacher uses unmarked node states from relation-specific degree features, then tries to identify endpoint pairs after global message aggregation. It has no query-conditioned source/target marker input. This is a plausible explanation, not proven by this run. Do not change the model and rescore this opened development split.

Raw per-query logits/probabilities/predictions, per-cluster outcomes, all three checkpoints, epoch histories, bootstrap draws, independent replay, source hashes and logs are archived under [`teacher/`](teacher/). `protocol_provenance.json` records that the prediction/replay/bootstrap scripts were added after fitting only to preserve and audit these frozen outputs. The CPU model identifier, peak RSS and energy were unavailable/not measured; no serving timing was run because the teacher failed adequacy.

## Next execution

The v2 teacher run above is complete; the following command reproduces its fit:

```bash
python experiments/r65_neural_to_rule/train_teacher.py \
  --config experiments/r65_neural_to_rule/configuration_v2.json \
  --train results/r65_neural_to_rule_h2_20261206_r2/data/train.jsonl \
  --development results/r65_neural_to_rule_h2_20261206_r2/data/development.jsonl \
  --output results/r65_neural_to_rule_h2_20261206_r2/teacher
```

Apply the frozen adequacy gate (≥95% query accuracy for each teacher seed) before extracting a rule table or measuring H2 retention/efficiency. No confirmation split may be generated in this development run.
