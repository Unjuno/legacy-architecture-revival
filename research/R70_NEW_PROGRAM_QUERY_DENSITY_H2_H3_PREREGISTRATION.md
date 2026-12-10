# R70 preregistration: new-program query-density replication (H2 and H3)

Registration-time status: **PREREGISTERED DESIGN ONLY** (2026-12-06, before R70 generation or model fitting). The original hypotheses, configurations, exclusions, and decision criteria below are the frozen preregistration. **Execution status: COMPLETE; narrow H2 and H3 PASS** under those registered criteria. See the dated outcome addendum at the end of this document and the immutable [R70 result archive](../results/r70_new_program_20261206_r1/REPORT.md).

## Rationale and scope

R69 found a conditional H3 pass at Q=128 and Q=256, but reused the three program-specific R68 rule tables and MLP checkpoints on fresh graphs. R70 asks whether this query-density condition replicates on previously unused generated programs when the teacher, extracted table, and MLP are learned separately for each program. R70 is limited to the synthetic one-step relation-composition task; it is not transfer to language or a causal explanation for historical failures.

H2 and H3 will have separate gates and outcomes:

- **H2:** a teacher's inference behavior transfers to its compiled marker-passing table with retained quality and lower serving cost.
- **H3:** the compiled marker route compares favorably with a directly trained small MLP on the same new program and queries.

An H2 outcome cannot substitute for an H3 result, and vice versa.

## Frozen candidate design

- **Previously unused program seeds:** `{6803, 6827, 6841}`. Before generation, source history and all R65–R69 manifests were checked with no matches; see the reproducible [seed-exclusion audit](R70_PROGRAM_SEED_EXCLUSION_AUDIT.md). If a collision is discovered later, do not replace a seed silently; amend and recommit before data access.
- **Teacher/MLP seeds:** `{41, 53, 67}` per program. No seed/model selection from confirmation.
- **Program definition:** reuse the audited R65 v3 sampler: a seeded permutation of the 16 ordered base-relation pairs, assigned evenly across derived relations 4–7. Oracle program tables are generator/auditor-only and never enter training or inference.
- **Training corpora:** 6,000 fit clusters/program, PCG64 seed `program_seed*10+1`, entity count uniformly selected from even values in `[16,24)`, eight balanced queries/cluster. A separate 1,200-cluster source-fit development split uses seed `program_seed*10+2`, entity count uniformly selected from even values in `[24,40)`, and eight balanced queries/cluster. It is used only for the R67 teacher's preregistered early stopping and R70 model adequacy; it is not one of the Q=128/256 evaluation workloads. Train the frozen R67 query-marked 2-layer width-64 R-GCN teachers and the frozen R68 `20→64→64→1` path-query MLPs on fit rows only. R-GCN optimizer, batching, early stopping and determinism must match R67/R68 configs; MLP optimizer, 100-epoch final-epoch-only fit, feature order and determinism must match R68. No attention in either inference route.
- **Development workloads:** new fixed-size graphs at Q `{128,256}`, 300 clusters/program/Q, exactly 62 entities and 132 unique directed base edges/graph. PCG64 development stream seed is `program_seed*100+92`; process Q levels in ascending order. Queries are distinct ordered non-self pairs, balanced equally across relation IDs 4–7 and TRUE/FALSE within each relation. IDs/namespaces are disjoint by program, Q and split.
- **Confirmation workloads:** same sizes/balance, 600 clusters/program/Q, PCG64 stream seed `program_seed*100+93`; use fresh entity/cluster IDs and do not reuse development or R69 graphs. Generate/independently audit all eligible confirmation files and commit them before one-time scoring.
- **Artifact loading:** marker runtime loads only the 16-rule table compiled from teacher probes. MLP runtime uses its fixed trained checkpoint and 20 path features. Teacher runtime is measured only for H2. Extraction and all fitting are offline; record their time/artifact costs separately.

## Hypotheses and decision criteria

### H2: teacher-to-marker transfer on new programs

**Development adequacy:** every teacher seed must reach ≥95% answer accuracy; all 16 extracted rules must match the auditor-only program table; marker route must reach ≥99% on development. An inadequate teacher/table makes H2 `NOT_RUN_INADEQUATE` for that program. No confirmation labels for an ineligible program may be scored.

**Confirmation quality:** for every program × seed × Q, teacher and marker each score ≥95%, marker is no more than 1 percentage point below teacher, and the paired graph-cluster bootstrap 95% upper bound for teacher-minus-marker is ≤1 pp.

**Serving/resources:** complete-path marker throughput is at least 2× teacher; marker deployed table bytes and isolated peak RSS are each ≤ teacher. Measure full JSON parsing, graph/index construction, inference and answer output; artifact load/offline costs are separate. H2 adjudication is per Q and a family PASS requires all 9 program × seed cells.

### H3: marker passing versus direct MLP

**Development adequacy:** each frozen MLP seed scores ≥95%; each marker seed scores ≥99%; the R70 data audit and R67 extraction audit pass. An inadequate MLP or marker makes H3 `NOT_RUN_INADEQUATE`; do not tune on the opened development graphs.

**Confirmation quality:** per program × seed × Q, marker and MLP each score ≥95%, marker is no more than 1 pp below MLP, and the paired graph-cluster bootstrap 95% upper bound for MLP-minus-marker is ≤1 pp.

**Serving/resources:** per cell, the paired graph-cluster bootstrap 95% lower bound for MLP latency / marker latency must be ≥2×; marker artifact bytes and route-specific isolated peak RSS must be ≤ MLP. A per-Q H3 family PASS requires all 9 program × seed cells. Report Q=128 and Q=256 separately and preserve `PASS`, `FAIL`, `UNCERTAIN`, and `NOT_RUN`.

### Bootstrap, runtime and environment

- Accuracy-difference bootstrap: 10,000 paired graph-cluster draws, seed `701314 + 1000*program_index + 100*Q_index + model_seed_index`.
- Latency-ratio bootstrap: 10,000 paired graph-cluster draws over per-cluster means of three alternating-order repeats, using a separately registered seed base `711314 + 1000*program_index + 100*Q_index + model_seed_index`.
- Program, Q and model-seed indices follow ascending order exactly as listed above. Preserve each seed, draw count and CI; save all per-cluster raw timings/predictions and independently recompute intervals in replay.
- Batch size one, FP32, one CPU thread; three repeats per graph, warm-up calls excluded. Include JSON parsing, graph/entity indexing, marker closure and answers, or MLP path-feature construction, model execution and answers. Artifact load is reported separately. Use route-specific isolated memory workers; the marker worker must import neither Torch nor NumPy.
- Record CPU model, affinity, clocks/governor availability, Python/numpy/torch, precision, backend and energy-meter availability before scoring. Do not compare cross-host speed values as architecture effects.

## H/T/D/C/U

- **H:** at Q=128 and/or Q=256, newly extracted marker tables retain the direct MLP's answer quality and reach ≥2× full-path throughput with no greater inference bytes or isolated RSS; separately, tables retain adequate teacher behavior under H2 gates.
- **T:** freeze source/config; generate and audit per-program fit and source-fit-development data; fit model parameters on the fit rows with the separate source-fit development split used only for early stopping/adequacy; freeze extraction and model artifacts; pass per-program Q=128/256 adequacy gates; commit fresh confirmation data and audits before one-time scoring; score once; independently replay predictions, timings and bootstraps; measure H2/H3 routes and isolated RSS; adjudicate each Q separately.
- **D:** apply the H2 and H3 criteria independently for each new program × seed × Q, with all-nine-cell family rules; no post-confirmation threshold changes or selective seed/program reporting.
- **C:** this remains a fixed vocabulary, balanced, nonrecursive one-step generator; teacher/MLP may learn generator regularities; path-feature extraction may dominate at different Q; CPU/Python implementations may favor one route.
- **U:** only three new sampled programs, two registered Q values, one synthetic task family and one backend; no natural language, recursion, energy measurement, or direct historical-cause test.

## Integrity requirements and next step

Before any R70 data generation, commit the exact config, program-seed exclusion check, generator, auditors, teacher/MLP trainers, extractor, full-path evaluator, H2/H3 bootstrap/replay, route-specific memory workers, per-Q adjudicators, environment capture, execution commands and SHA256 manifest. Record H1 as not tested. Preserve every failed attempt and all raw confirmation outcomes; never overwrite a prior result. If a task/seed/model criterion must change, amend and commit a new preregistration before touching the dependent data.

At registration, R70 was the next test of whether the R69 query-density condition transfers across program variation. Its results and interpretation are recorded in the post-run addendum below. The broader program remains active; the next work should prioritize raw-text structure acquisition or document that no eligible rights-cleared task is available.

## Post-run outcome addendum (2026-12-06)

R70 was executed and independently replay-audited. On three newly sampled synthetic one-step relation-composition programs, compiled marker tables passed H2 against the query-marked R-GCN teachers and H3 against direct path-feature MLPs at Q=128 and Q=256. All nine program × model-seed cells passed at each query density. Marker and MLP accuracy was 100%; teacher accuracy ranged from 99.911% to 99.974%. The preregistered full-path speed-CI lower bounds were 43.33–46.88× versus teacher and 2.88–3.18× versus MLP at Q=128, and 69.37–75.05× / 4.07–4.23× at Q=256. Independent replay and seed-specific memory audits passed. Full details and raw artifacts are in the [R70 report](../results/r70_new_program_20261206_r1/REPORT.md).

Scope remains narrow: requests begin with structured entity IDs and relation-labeled edges, use one CPU/backend, and implement one-step relation composition. The result does not test language parsing, recursive inference, multiple backends, historical causation, or offline break-even economics. A later scope audit notes that replay reuses the original model implementations and weights. See [R70 scope and replay audit](R70_SCOPE_AND_REPLAY_AUDIT.md). Preserve those limitations; do not infer a general architectural advantage from this result.

A separate post-hoc lifecycle diagnostic initially missed the archived three-seed extraction timer; the superseding r3 sensitivity analysis records it as ~0.033–0.035 s/program. Per-seed extraction time is not separately available. Charging the full batch per seed barely changes H3 amortization and gives an H2 upper scenario of 1–3 graph-cluster requests depending on query density. This does not alter the registered serving-only H2/H3 decisions. See the preserved [r2 initial calculation](../results/r70_lifecycle_amortization_20261206_r2/README.md) and [r3 correction](../results/r70_lifecycle_amortization_20261206_r3/README.md).
