# R67 confirmatory report

## Decision

**PASS** on the frozen H2 gates for all three registered synthetic programs and all nine program × teacher-seed cells. The overall Legacy Architecture Revival objective remains ACTIVE.

## Hypotheses and criteria

R67 tested whether the frozen R65 query-marked R-GCN-to-16-rule-table extraction/runtime pipeline transfers to three independently sampled balanced one-step relation-composition programs. Per cell, the frozen requirements were teacher accuracy ≥95%, student within 1 percentage point, paired graph-cluster-bootstrap teacher-minus-student upper CI ≤1 pp, student/teacher full-path throughput ≥2×, rule table bytes ≤checkpoint bytes, and student isolated peak RSS ≤teacher. Data, extraction, output replay, and memory audits also had to pass. Protocol and amendments are linked in the README.

## Results

All students scored 100% on 38,400 confirmation queries per program/seed. Teacher accuracy ranged 99.8880%–99.9870%. Teacher-minus-student accuracy differences were −0.0130 to −0.1120 pp; all nine 95% cluster bootstrap CIs lay below zero (upper endpoints −0.0026 to −0.0286 pp). Student full-path throughput ratios ranged 10.36–11.07×. A 498-byte rule table replaced a 176,823-byte teacher checkpoint per seed. Corrected isolated RSS ranged 47,488–47,616 KiB for the table route and 213,004–213,280 KiB for teachers. Energy was not measured.

Independent audits passed for all 14,400 confirmation clusters, all nine extractions, 43,200 program/cluster-seed graph evaluations and 345,600 saved route predictions across the three programs (115,200 each), all bootstrap draws, and 18 isolated memory workers; no audit errors were reported. Confirmation data were generated only after each of the three development gates passed. Oracle data were not read by inference/evaluation.

| Program seed | Accuracy | Speed ratio range | Table bytes | RSS table / teacher KiB | Adjudication |
|---:|---|---:|---:|---:|---|
| 6673 | student 100%; teacher 99.9375–99.9870% | 10.36–10.85× | 498 | 47,488–47,616 / 213,048–213,280 | PASS |
| 6689 | student 100%; teacher 99.8880–99.9870% | 10.37–10.65× | 498 | 47,616 / 213,148–213,248 | PASS |
| 6701 | student 100%; teacher 99.9167–99.9505% | 10.36–11.07× | 498 | 47,616 / 213,004–213,260 | PASS |

## Costs and limitations

Timing is per cluster, batch one, CPU FP32, and includes JSON deserialization, query representation/tensorization, inference/rule execution, and answer materialization. Artifact load is separately reported. This ran on one host (AMD EPYC 9V74, five visible CPU affinities, Linux 6.18.64, Python 3.12.14, NumPy 2.3.5, Torch 2.6.0+cpu); CPU governor/frequency unavailable. Student RSS worker imports no Torch; teacher RSS includes Torch. The first RSS attempt did import Torch on both routes and is archived but excluded. Energy was not measurable.

H2 is supported only on three generated nonrecursive one-step programs where the teacher can be compiled exactly into 16 relation rules. This is not H1 evidence that representation improvements fix a fixed classical mechanism, nor H3 versus a simple MLP. It does not include natural-language extraction at serving time, recursive reasoning, broader OOD semantics, or evidence about historical failure causes. A fresh H3 comparison against a competent lightweight neural baseline and a separate language-to-structure transfer study remain necessary.

## Reproduction

See [R67 run README](README.md), [preregistration](../../research/R67_MULTI_PROGRAM_H2_PREREGISTRATION.md), frozen config `experiments/r67_multi_program/config.json`, and SHA256 manifests. Full per-seed metrics, raw predictions, bootstrap draws, independent audits, all model checkpoints, generated corpora, and corrected memory measurements are retained in this directory.
