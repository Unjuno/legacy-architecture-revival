# R63 controlled text-to-graph transfer screen

Registered: 2026-12-05. Status: **PREFLIGHT IN PROGRESS; attempts 001 and 002 failed train-coverage gates.** R63 is a project-authored synthetic task; no third-party benchmark text or template is copied. The benchmark generator, manifests and derived data are released under CC0-1.0 (project decision), unless a repository-level license policy requires a more permissive compatible notice. No commercial API or external compute is used.

## Goal and scope

Test whether a modern offline sentence representation can improve extraction of typed directed relations into a fixed classical path executor, and whether the extracted representation can be compiled into a lightweight attention-free runtime. Unlike R61/R26, the end-to-end path begins with English-like statements and questions. The task deliberately remains bounded and does not establish open-domain language understanding or historical causation.

The fresh task uses four project-authored relation types (`contains`, `precedes`, `assigned_to`, `derived_from`) and opaque randomized entity names. Each example contains six facts, one query, and exactly one two-premise typed relation-composition rule. The initial screen uses TRUE (a one-step derived relation) versus UNKNOWN (no derivation under open-world semantics); it does not claim FALSE detection. This scope tests one inference step only; multi-step composition and three-valued classification are deferred. At least 16 pre-reviewed surface templates per fact relation and 16 each for rules and queries are required. Templates are grouped into semantic lineages, with at least four distinct lineages in each split (train/development/confirmation); lexical lineages may not cross a split. Surface families for facts, rules and queries are assigned independently and crossed, not tied to one example index. Graph-generation seeds are also disjoint. R18/R19 template strings, R3's 72 mechanics-only surfaces, and bAbI test material are forbidden inputs. Query entity positions, distractor order, the three frozen rule schemas, and answer class are crossed and recorded. Proof depth is 1 for TRUE and 0 for UNKNOWN.

## H/T/D/C/U

### H1 — representation change, fixed executor

- **H:** On held-out paraphrase lineages, a frozen local MiniLM encoder with a train-fitted linear relation/argument-order head, followed by a fixed typed graph/path executor, improves answer accuracy over a frozen high-coverage cue parser A while the executor itself is identical.
- **T:** Generate training only, fit at least 3 fixed seeds, measure exact edge extraction (relation and direction jointly), query parse accuracy, and final answer accuracy. Compare A, sparse TF-IDF/logistic F, MiniLM B, and gold structure O. Audit every text/edge/query/answer against an independently regenerated graph. No dev/confirmation output until the train-only gate is passed and a separate protocol amendment freezes sample sizes.
- **D:** Feasibility advances only with ≥10,000 training fact sentences, ≥4,000 distinct graph clusters, ≥1,000 examples per relation, both orientations ≥20% per relation, both answer/depth strata ≥500 queries, 100% generator/verifier agreement, exact template-lineage disjointness, and cue parser A below 90% on a predeclared held-out-lineage synthetic mechanics sample. This is only a scope gate, not H1. The current generator remains under review and must not be run until the manifest, renderer and independent verifier pass the pre-generation freeze checklist. Confirmatory H1 (to be frozen in a dated amendment before development): B−A ≥3 percentage points, paired graph-cluster bootstrap 95% CI lower bound >0, edge macro-F1 ≥0.85, answer accuracy ≥0.90, and O=100%.
- **C:** MiniLM may exploit predicate names or regularities; generated English is narrow; encoder pretraining overlap is unknown; graph generation may create shortcuts.
- **U:** No human-authored evaluation, world knowledge, discourse coreference, or causal claim.

### H2 — transfer to light runtime

- **H:** A compile-time phrase/slot classifier or sparse compiled extractor plus the same classical executor retains teacher B answer quality within 1 pp and uses ≥2× faster batch-one complete-path inference, with model bytes and peak RSS no greater than B's route.
- **T:** After B passes development adequacy, fit a shallow rule/finite phrase map C using training data only. Measure raw text to answer for B and C, including tokenization, feature extraction/classification, graph construction, execution, and decode. Record offline extraction, fitting, compilation and persisted artifact sizes separately. No external model at runtime.
- **D:** PASS only if the 95% CI upper bound of B−C answer accuracy is ≤1 pp, the lower 95% speedup bound is ≥2×, and C artifact bytes and peak RSS are each ≤ the B route. FAIL if adequacy misses or either efficiency bound is decisively below threshold; otherwise UNCERTAIN.
- **C:** Teacher errors propagate; a finite grammar may favor compilation; framework/startup/backend effects may dominate.
- **U:** Transfer is only to this registered finite domain; lifecycle cost is reported separately.

### H3 — classical execution versus a light neural baseline

- **H:** Given identical gold graph/query structures, the fixed classical typed-path/marker executor is noninferior in quality and ≥2× faster end to end than an adequately trained width-64 R-GCN and a parameter-matched MLP where the MLP can consume the same fixed serialization.
- **T:** Separate gold-input route from text-extraction route. On identical graph/query cases, run classical marker/path executor, BFS, R-GCN, and MLP. H3 excludes parsing only by design, but must include the same graph construction/serialization boundary for all methods and report setup separately. Require ≥3 seeds and paired graph-cluster bootstrap.
- **D:** Classical must be within 1 pp of the best adequate baseline; lower 95% speedup CI ≥2×; learned bytes and peak RSS no greater than the compared neural route. If neural baseline is <95% mean or <90% per seed on development, H3 is NOT_RUN for that comparator.
- **C:** Python implementation versus dense framework cost can explain the gap; BFS may dominate marker passing; graph size and backend matter.
- **U:** One host, CPU, finite synthetic tasks. No architecture-family or historical-cause conclusion.

## Resource and reproducibility limits

Use the local pinned MiniLM ONNX asset already used in R18 (`all-MiniLM-L6-v2`, revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, Apache-2.0) and CPU ONNX Runtime. First inspect `nproc`, RAM, disk and environment; maximum 3 threads per process, batch size 1 for serving measurements, no GPU requirement. Report all parser/tokenizer/encoder/executor costs, artifact bytes, peak worker RSS, software/backend versions, CPU model/governor if available, and clock conditions. Energy is NOT_MEASURED without a physical meter.

Raw generated data, split manifests, scripts, seed list, all failed runs and independent audits go to `results/r63_*`; never overwrite. `research/STATUS.md`, `research/AGENDA.md`, and README must record the result, limitations and next step. Do not add a test run or alter thresholds until the train feasibility gate and separate development preregistration are committed. Do not mark the overall project complete from an individual R63 result.

## Pre-data semantic review

Every relation sentence must have one unambiguous directed edge; rule sentences must preserve variable identity and direction; question templates must specify endpoint order. Two reviewers (project maintainers) must inspect all template families before any data generation. The independent verifier must use separately implemented rendering and graph/oracle logic. Any semantic change after data generation requires a superseding version and fresh seed namespaces.


## Amendments required before another train generation

R63 attempts 001/002 are immutable failures; do not tune any model on them. Attempt 002's independent rule replay found 43/6,000 UNKNOWN labels that are derivable from observed facts. Before R63-v3 generation, the generator must enumerate the complete one-step closure for every candidate query after all six facts and the rule are fixed, then sample TRUE and UNKNOWN questions from the corresponding disjoint sets. It must cross all relation labels through body1, body2, head and distractor roles and both argument orientations where meaningful, with the exact expected role table frozen in a generator spec. TRUE and UNKNOWN questions must be matched on query predicate and source/target degree-position bins; if no matched UNKNOWN exists, reject/redesign the graph. The independent verifier must compute closure independently and check every row; the audit must report relation × rule-role × semantic-direction counts. The design-only matrix is saved at `experiments/r63_text_to_graph/schema_factorial_v1.json` and passes `scripts/verify_r63_factorial.py`; this does not clear generation. A synthetic micro-fixture with deliberate extra derivable distractor paths and reverse edges must prove that the oracle catches incorrect labels and that the generator avoids them. No 12k archive or MiniLM run until this fixture, the cross-tab and two independent reviews pass. Preserve the first two attempts and the invalid orientation metrics as NOT_MEASURED.

## Pre-data quality gate status

- R63 template-manifest structural audit: **PASS** (96 entries, no normalized exact overlap with R18/R19/R61); semantic quality remains review-based, not proven by the script.
- Adversarial one-step closure fixture: **PASS** (`scripts/verify_r63_fixture.py`); catches both a derivable row mislabeled UNKNOWN and a nonderivable row mislabeled TRUE.
- Full schema-role factorial design: **PASS_DESIGN_MATRIX** (24 ordered schemas; each relation appears six times per theoretical body1/body2/head/unused slot; 96 schema × orientation × answer cells). A separate mechanics fixture checks closure and a matched query pair. These are design/fixture checks, not generated-data coverage. Semantic-direction data generation remains NOT_RUN.
- Independent second semantic reviewer: **NOT_AVAILABLE in the current execution context**. The existing one-reviewer template note does not meet the plan's two-reviewer freeze requirement.
- Therefore R63-v3 generation and all model fitting remain **BLOCKED**. Next implementation-only task: design and mechanically verify a complete schema/counterbalancing table; obtain a second review if available. Do not treat the two prior failed archives as data for model training or tune to their errors.


The design matrix and closure-sampler microfixture both pass in [R63 design audit R1](../results/r63_design_audit_20261205_r1/README.md); `schema_fixture_002.json` reports fixture-level relation/orientation counts and is explicitly not an observed corpus coverage result. The adversarial fixture includes a degree-matched TRUE/UNKNOWN query pair with the same predicate and source entity. No new dataset was generated. Bulk generation remains unimplemented and the second semantic review remains unavailable; v3 is still blocked.

**Correction:** the earlier `schema_fixture_002` orientation and observed-fact counts were invalid because they were derived from loop state and an incorrect per-cell count. Preserve those records but exclude the affected metrics. The replacement tagged-edge fixture is archived as `tagged_schema_fixture_v003.json` and `correction_003.json`; it is still mechanics-only and does not establish generated-data coverage.


## In-memory graph scaffold draft 001

A clean graph-construction draft has passed an independent in-memory audit: 24 ordered schemas × 2 orientations = 48 cells; each cell has two rule-derived paths and a matched TRUE/UNKNOWN query pair; no label mismatches. Each predicate has 12 instances in each path role and balanced semantic direction (48/48). Details are in [draft result](../results/r63_design_audit_20261205_r1/factorial_graph_draft_001_README.md). The draft has not rendered text or written a corpus. Second semantic review remains unavailable, so bulk generation and model training remain blocked.
