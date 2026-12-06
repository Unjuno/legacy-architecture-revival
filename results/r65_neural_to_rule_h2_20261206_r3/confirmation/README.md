# R65 v3 H2 confirmation result

**Confirmation audit: PASS. Independent outcome replay: PASS. Independent memory audit: PASS. Frozen H2 decision: `PASS`.** The one-time confirmation set was generated after protocol commit `81e6b83`, independently audited and committed before scoring in `ec9b120`. No retraining or threshold changes occurred after scoring.

## Accuracy and retention

| Teacher seed | Teacher exact accuracy | Extracted-rule student | Ideal O | Paired cluster 95% CI, teacher − student |
|---:|---:|---:|---:|---:|
| 41 | 99.9583% | 100.0000% | 100.0000% | [−0.0651, −0.0234] pp |
| 53 | 99.9453% | 100.0000% | 100.0000% | [−0.0781, −0.0339] pp |
| 67 | 99.9635% | 100.0000% | 100.0000% | [−0.0573, −0.0182] pp |

Each teacher exceeds the registered 95% adequacy boundary; every student is within 1 percentage point and the paired 95% CI upper bounds are below zero. O is 100% for all three seeds. Each table has 16 rules and is exactly the same across seeds and matches the diagnostic hidden rule table. The oracle comparison is a diagnostic only.

The independent replay recalculated all 115,200 teacher/student/O confirmation outcomes from the committed 4,800 clusters and reports zero mismatches. The separate memory audit covers six isolated processes with zero errors.

## Complete request path and capacity

Each timed request parses one JSON cluster, builds teacher query-graph tensors and executes the R-GCN or runs the extracted typed relation join, then materializes query booleans. Batch size is 1. We ran three full passes over all 4,800 clusters per route/seed after warmup; disk I/O and model/table load are excluded from latency and included in separate worker-memory measurements. CPU: AMD EPYC 9V74, five visible vCPUs under KVM; one thread; PyTorch 2.6.0+cpu FP32. Clock frequency/governor were unavailable and clocks were not pinned; reported throughput is host/backend-specific.

| Seed | Teacher p50 / p95 ms per cluster | Student p50 / p95 ms | Teacher clusters/s | Student clusters/s | Student / teacher |
|---:|---:|---:|---:|---:|---:|
| 41 | 1.467 / 1.901 | 0.116 / 0.178 | 657.6 | 7,940.9 | 12.08× |
| 53 | 1.473 / 1.912 | 0.118 / 0.153 | 655.8 | 8,250.4 | 12.58× |
| 67 | 1.451 / 1.783 | 0.116 / 0.164 | 673.6 | 8,320.6 | 12.35× |

The JSON rule table is 129 bytes per student versus 176,823 bytes per teacher checkpoint (530,469 bytes for all three seeds). Isolated worker peak RSS, including interpreter startup and model/table load, was 224,664 / 224,880 / 224,616 KiB for teachers 41/53/67 and 9,600 KiB for each student process. The student worker used about 23.4× less peak RSS. Energy was not measured. The shared-process evaluator RSS is not used for the route comparison.

Offline teacher training took 701.614 s on the same CPU environment. The table was extracted from 16 minimal two-edge probes per seed (64 candidate consequent queries per seed); extraction wall time was not measured. Confirmation required no model fitting.

## Frozen gate decision and scope

Every registered confirmation condition passes: teacher adequacy ≥95%; student is within 1 pp of teacher with the paired cluster-bootstrap upper bound ≤1 pp; student throughput ≥2× teacher; table bytes ≤ aggregate teacher checkpoint bytes; isolated student peak RSS ≤ teacher; and O=100%. The executable adjudicator records `PASS` for each seed and overall.

This confirms H2 transfer only for one synthetic, non-recursive, one-step relation-composition task with already structured graphs. It does not test natural-language extraction, H1, H3 versus a simple modern MLP, open-domain knowledge, or any historical failure cause. V2-to-v3 changes were not a controlled ablation, so the result does not prove why v2 underfit. The R65 result is strong but task-bounded; the overall Legacy Architecture Revival goal remains active.

## Reproduction and raw artifacts

The frozen checkpoint/table files, confirmation JSONL and oracle diagnostic, raw per-query predictions, all latency samples, bootstrap draws, route RSS samples, independent audit reports, commands, environment and SHA256 manifests are stored under this directory and its parent `teacher/`, `extraction/`, and development `evaluation/` folders. Re-run `scripts/evaluate_r65_confirmation_v3.py` only as a separate reproduction; do not overwrite the authoritative run.
