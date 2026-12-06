# R68 marker-passing versus MLP H3

**Status: all three development gates PASS; confirmation-data audit PASS; confirmatory scoring not started.** R68 compares an extracted 16-rule marker-passing executor with a small 5,569-parameter MLP on three new synthetic one-step rule programs. Protocol: [R68 H3 preregistration](../../research/R68_CLASSICAL_VS_MLP_H3_PREREGISTRATION.md). This is H3 only; no historical-cause inference.

## Frozen design and development gates

The source/config freeze is [R68 source manifest](../../research/R68_SOURCE_SHA256SUMS.txt), committed before registered data generation. The MLP receives a 20-feature vector per query: 16 directed two-edge path indicators and four derived-relation bits; feature generation is included in end-to-end serving cost. The classical table is compiled from 16 fixed teacher probes. Teacher and MLP fit only on train rows. Development requires teacher ≥95%, marker ≥99%, MLP ≥95%, and independently audited extraction.

Three independently sampled programs (6713, 6733, 6761) each have 6,000 train and 1,200 development clusters. Independent generation/closure/entity audit passed with zero errors and zero train/dev entity overlap. For every seed, teachers were 99.9167–100%, tables 100%, and MLPs 100%. All three extraction audits and dev gates passed. Detailed fitting outputs, predictions, checkpoints, and hashes are preserved under `teacher/`, `mlp/`, `extraction/`, `development_evaluation/`, and `TRAINING_DEV_SHA256SUMS.txt`.

## Confirmation status

Fresh confirmation data contain 14,400 graph clusters (4,800 per program), generated only after all dev gates passed; the independent structural/closure/split auditor passed with zero errors and no entity overlap. No confirmation predictions, model scores, runtime comparisons, or RSS results have been produced. The scorer, replay auditor, bootstrap, memory profiler, and adjudicators were committed in the source freeze before confirmation generation. Confirmation status is reported separately; development results are not H3 confirmation evidence.

## Limits

All data are generated and nonrecursive. The task supplies relational edges and relation IDs; it does not evaluate natural-language extraction, recursive reasoning, open-domain/OOD semantics, or historical failure causes. One CPU host only; energy and frequency/governor are not available. Temporary preflight fixture scores are documented separately and are not study results.
