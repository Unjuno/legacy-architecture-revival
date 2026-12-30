# End-to-end evidence boundary audit (2026-12-08)

Status: **SOURCE/ARCHIVE AUDIT ONLY; no new data or scores.** This audit checks what the strongest H2/H3 records actually measured against the program objective. It does not pool metrics, change a gate, or establish historical cause.

## Main conclusion

The program has reproducible evidence that compact symbolic execution can be much faster and smaller than neural inference **after a correct finite structure/rule set is already available and reused across enough queries**. It does not yet have a complete system showing that modern representation construction supplies such structures accurately and cheaply from meaningful language inputs, while retaining a teacher's answer quality and meeting the full lifecycle cost target.

## What the strongest H2/H3 results tested

### R67: H2 only

R67 tested transfer from a query-marked R-GCN into a 16-rule marker table over three independently sampled, balanced **nonrecursive one-step** programs. Every program×teacher-seed cell passed: marker answer accuracy 100%, teacher 99.888–99.987%; serving throughput 10.36–11.07× teacher; table 498 bytes vs. 176,823-byte checkpoint; route-specific RSS lower. The compared runtime inputs were typed relation graphs and queries. No language encoder, natural-language graph acquisition, MLP H3 comparator, recursion, or historical source reconstruction was part of the result. Teacher fit and rule extraction were offline.

### R70: H2 and H3, conditional workload

R70 sampled three fresh programs in the same one-step synthetic family, trained the teacher and direct MLP per program, and tested Q=128 and Q=256. Both H2 and H3 passed all nine program×model-seed cells at each Q. At Q=128, marker/MLP latency-ratio CI lower bounds were 2.88–3.18×; at Q=256 they were 4.07–4.23×. Marker accuracy was 100%; MLP accuracy was 100%; teacher was 99.911–99.974%. Full serving paths included JSON parsing, graph/query conversion, route execution, and answer output. Structured graphs were supplied; no language parsing or semantic structure extraction was charged. One CPU host/backend was used, and artifact load was measured separately.

R68/R69 establish that the speed condition depends on workload density: the same class of methods failed a 2× speed gate at Q=8 and Q=32, then passed at Q=128/256. R70's own lifecycle sensitivity analysis records extraction at roughly 0.033–0.035 seconds per program, but teacher-training cost is offline and amortization depends on query volume, how long a rule set remains valid, and how often it must be rebuilt. These are narrow deployment scenarios, not general end-to-end language-system economics.

## Evidence against overgeneralization

- R67's frozen protocol explicitly says its result is not H3 vs. MLP; only R70 added that comparator.
- R70 is a small, finite, balanced rule family. It does not test open-world semantics, recursion, long-horizon proof, dynamic updates, language ambiguity, or acquired-structure error.
- R68's low-density fail and R27's WFA-compatible linear classifier failure show that neither “classical” nor “lightweight” guarantees a win.
- HDC results (R0/R22–R25/R32) show representation gains can be outweighed by runtime encoder cost or student quality loss; they do not close the language-to-structure-to-answer path.
- R80–R82 show that model-to-ProbLog/typed-record outputs can fail at syntax or schema boundaries. R82 improves one paired seed but fails the preregistered adequacy gate, and its opened dev set cannot be reused.
- R104's paired role-aware pooling development result fails the frozen baseline/oracle adequacy gates; confirmation remains ungenerated.

## Project success criteria audit

| Criterion | Current evidence | Status |
|---|---|---|
| Attention-free structured execution | R67/R70 table runtime has no neural model; structure is supplied | Narrow component evidence |
| H2 retention within target | R67/R70 pass on one-step synthetic supplied structures; R25/R61 fail elsewhere | Conditional |
| H3 ≥2× vs lightweight model | R70 passes at Q=128/256; low-density R68 fails | Workload-conditional |
| Meaningful language→structure acquisition | R75 is pre-data pending independent human review; R80–R82 fail adequacy | Not established |
| Full path includes structure creation | Existing H2/H3 paths begin with structured graphs/rules | Missing for the central deployment claim |
| Offline cost/amortization and update costs | Some fit/extraction reports and R70 sensitivity exist; no general update-frequency regime validated | Partial / task-specific |
| Independent seeds, data, uncertainty | Present in R67/R70 within generated program family | Pass for those narrow claims only |
| Historical cause established | No controlled historical reconstruction isolates representation from search/integration/coverage | Not established |

## Next-cycle decision rule

1. Do not repeat supplied-graph one-step H2/H3 studies; R67/R70 already establish a conditional region and R68/R69 map density sensitivity.
2. Keep R75 primary only if independent review becomes available; its generation gate remains closed until all semantic and trigger/tag review requirements pass.
3. R101 remains a distinct deeper compiled-rule candidate but is also blocked on independent source review and its teacher-extraction feasibility; do not generate task rows while those source gates remain closed.
4. FOL-NLI is not the immediate substitute: its inspected grammar does not prove the release's data lineage/reproduction, its solver helper attempts network access/build, and the structured proof-classification question needs a distinct task justification.
5. A project-authored CC0 multi-step language-to-structure candidate already exists at R83, with a hash-bound independent review packet prepared on 2026-12-08. Do not create a duplicate task while that review is outstanding. R83 can test H1 only; its transformer remains in the serving path, and it does not test agenda acceptance/coherence or the full lightweight deployment goal. If that packet cannot clear independent review, continue source/protocol work and seek a genuinely different, independently judged task before generating data. Any eventual full-path study must include a competent fixed symbolic A, strong teacher B, structure-only oracle O, attention-free compiled C, and same-input lightweight neural executor F, with lifecycle break-even across query volume and rule-update rate. Keep H1, H2 and H3 separate.

The goal remains **ACTIVE / NOT COMPLETE** until the complete path passes quality, full-path speed, memory, runtime-attention and uncertainty criteria, or a source-grounded systematic limit is established.

## Audited records

- R67 report: [`results/r67_multi_program_20261206_r1/REPORT.md`](../results/r67_multi_program_20261206_r1/REPORT.md); protocol: [`research/R67_MULTI_PROGRAM_H2_PREREGISTRATION.md`](R67_MULTI_PROGRAM_H2_PREREGISTRATION.md).
- R70 report: [`results/r70_new_program_20261206_r1/REPORT.md`](../results/r70_new_program_20261206_r1/REPORT.md); protocol: [`research/R70_NEW_PROGRAM_QUERY_DENSITY_H2_H3_PREREGISTRATION.md`](R70_NEW_PROGRAM_QUERY_DENSITY_H2_H3_PREREGISTRATION.md); lifecycle sensitivity is in that protocol's outcome addendum and [`results/r70_lifecycle_amortization_20261206_r3/README.md`](../results/r70_lifecycle_amortization_20261206_r3/README.md).
- R68/R69 reports: [`R68`](../results/r68_classical_mlp_h3_20261206_r1/REPORT.md), [`R69`](../results/r69_query_density_20261206_r1/REPORT.md).
- R80–R82 reports and R104 are summarized in [`PROGRAM_SYNTHESIS_20261207.md`](PROGRAM_SYNTHESIS_20261207.md).

No benchmark data or new model outputs were opened for this audit. It is based on committed preregistrations and result reports already in the repository.
