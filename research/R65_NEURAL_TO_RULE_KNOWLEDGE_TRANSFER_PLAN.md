# R65 neural-to-rule knowledge transfer H2 plan

Status: **PREREGISTERED / NOT_RUN.** Commit this protocol, generator, teacher scorer, transfer code, and independent verifier before generating any R65 data or scoring any R65 examples. Overall research goal remains active.

## Motivation and scope

R61's soft-label sparse student missed its frozen teacher-retention gate by 24.92 percentage points. R63 H3 showed that a classical marker-passing executor can answer a simple typed-path task accurately and quickly when given a supplied graph; R64 showed that the attempted role-conditioned MiniLM text representation was inaccurate and costly when left in the runtime path. R65 isolates a different H2 question: can a modern relational graph model's behavior be probed offline and compiled into a compact relation-composition table that drives marker passing at runtime?

This is a structured graph-to-answer study. It deliberately does not test natural-language extraction, H1, H3 versus a separate MLP, or historical failure causes. The teacher and student receive the same typed-edge graph and query. The student runtime contains no neural encoder or learned neural weights. Results would apply only to the registered bounded rule family.

## Primary sources and historical boundary

- Schlichtkrull et al. (2018), “Modeling Relational Data with Graph Convolutional Networks,” ESWC, DOI: [10.1007/978-3-319-93417-4_38](https://doi.org/10.1007/978-3-319-93417-4_38), arXiv: [1703.06103](https://arxiv.org/abs/1703.06103). Source for the relation-aware GNN teacher family, not for claims about its performance in this task.
- Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” DOI: [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4). Source for the lightweight activation/marker-passing execution family; R65 uses a deliberately bounded structured variant.

The experiment can establish present-day teacher-to-rule transfer on this synthetic task. It cannot identify why any historical system did or did not work.

## H, T, D, C, U

- **H:** a relation-composition table extracted only from a trained R-GCN's outputs on synthetic two-edge probe graphs can be run by a fixed marker-passing executor with no neural weights, retain teacher query accuracy within 1.0 percentage point on held-out graph instances, and achieve at least 2× end-to-end query throughput on the same host.
- **T:** train three fixed 2-layer width-64 R-GCN seeds (11, 23, 37) on generated graph/query clusters. A frozen extraction step submits one two-edge probe per ordered base-relation pair to each trained teacher, reads the four consequent-relation scores, and compiles the argmax relation into a table. The same table is used for every test graph. Evaluate teacher, extracted table student, and ideal hidden-rule O on new entities and graph topologies. Use paired graph-cluster bootstrap, 10,000 resamples, seed 65171.
- **D:** H2 **PASS** only if each teacher seed has ≥95% exact query accuracy on development, student mean accuracy is within 1.0 pp of teacher mean, the upper 95% CI for teacher−student loss is ≤1.0 pp, student throughput is ≥2× teacher throughput, the stored rule table is no larger than the aggregate teacher checkpoint, and O reaches 100%. If teacher adequacy fails, decision is `NOT_RUN_TEACHER_INADEQUATE`; if O fails, `NOT_RUN_TASK_OR_EXECUTOR_INVALID`; if either quality or efficiency gate fails after adequate teacher/O, `FAIL`; otherwise `UNCERTAIN` when intervals straddle a boundary.
- **C:** the R-GCN may memorize graph-size or degree artifacts rather than relation composition; probe behavior on minimal chains may not match behavior amid distractors; the table may fail when multiple paths or graph density change; a Python marker implementation may win only because of backend differences; fixed rule extraction may discard useful distributed or context-sensitive behavior.
- **U:** synthetic bounded rules only; one hidden rule table and one generator version; three training seeds share the same task distribution; no natural language or open-domain knowledge; probe cost is offline and amortization depends on the number of runtime queries; no historical-cause evidence; CPU energy may be unavailable.

## Frozen task and split proposal

The generator uses eight relation symbols: four base predicates and four derived predicates. A hidden non-recursive program maps each ordered pair of base predicates to exactly one derived predicate. The mapping is sampled once from generator seed `6517`, balanced so each derived predicate is selected equally often. Graph facts use base predicates only. A query `(source, derived_relation, target)` is TRUE exactly when there is a matching two-edge path under the hidden program; otherwise it is FALSE. No derived fact is fed back as a rule premise, keeping proof depth exactly one.

Generate 6,000 training clusters (seed 6517, 16–24 entities), 1,200 development clusters (seed 6518, 24–40 entities), and reserve 4,800 confirmation clusters (seed 6519, 40–64 entities) for possible later use. Each cluster has a fresh entity namespace, four guaranteed witness chains plus controlled distractor edges, and eight queries (four derivable positives and four matched negatives). Relation counts, degree, path multiplicity, and label balance are audited. Training/dev are generated first; do not create confirmation payloads unless the frozen development gate passes and scorer/verifier hashes have been committed. Split IDs and entities must be disjoint. All generation code and exact data hashes are archived. Synthetic data only.

**Range clarification before any data generation:** entity-count intervals above are half-open: train `[16,24)`, development `[24,40)`, confirmation `[40,64)`. Each graph has `2N` unique random distractor base edges plus four guaranteed witness chains, then exactly four positive and four negative queries (one positive/negative per derived predicate); duplicate edges are removed. Negative endpoint pairs are sampled only after computing the complete one-step closure. The oracle table is stored separately for diagnostics; training, extraction, and student scoring code may not load it.

## Systems and transfer boundary

- **D, teacher:** 2-layer relation-aware graph convolution (R-GCN), width 64, fixed architecture and optimizer/early-stopping rules to be frozen in executable config before data generation; seeds 11/23/37. Teacher classifies four possible derived relations for queried endpoint pairs.
- **C, transferred student:** for each of 16 ordered base-relation pairs, construct a minimal chain probe; query the trained teacher for each of four derived labels; compile the highest-scoring consequent into a 16-row relation-composition table. At serving, a deterministic typed marker-passing join applies the table to the input graph and answers queries. No teacher, embedding encoder, learned tensor, network, or external API is invoked.
- **O, oracle diagnostic:** the true hidden composition table and the same marker-passing executor. O is not a practical result.

Before running, freeze and publish the teacher model/training implementation, relation-table compiler, marker executor, independent output replay, and complete-path timer. Probe generation uses fixed minimal patterns and is separate from dev/confirmation labels. Record offline teacher training and probing/compilation costs separately. Runtime includes graph parsing/edge indexing, table lookup, marker propagation, query answer collection, and output; teacher runtime includes graph tensorization, all message-passing layers, scoring, and output. Both use batch size 1 on the same hardware and CPU limits. Also report per-query and per-cluster throughput, p50/p95, serialized teacher/table sizes, isolated-worker peak RSS, and backend/precision/thread configuration. If runtime kernels differ (PyTorch versus Python/NumPy), label the speed result implementation-specific and do not call it an architecture-level advantage.

## Independent checks and preservation

Use three training seeds, one independently generated development split, entity-disjoint splits, and paired graph-cluster confidence intervals. Retain raw teacher/student/O predictions, per-cluster outcomes, all bootstrap draws, model checkpoints, compiled tables, probe questions and teacher scores, logs, source/data/code/config hashes, package lock, runtime traces, CPU and OS details, and failed attempts. Never overwrite a run directory. Confirmation remains unopened unless its frozen development gate passes. H1, H2 and H3 claims remain distinct. Any speed claim must include the full serving route; offline cost is separately reported and amortization explicitly stated.

## Implementation gate

Before creating data, implement the R-GCN and verifier sufficiently to freeze exact software and optimizer settings; verify a train-only deterministic miniature fixture with hand-computed two-edge closure. Then commit the preregistration and generator. If the teacher cannot reach the adequacy gate on development, preserve the result as `NOT_RUN_TEACHER_INADEQUATE`; do not alter thresholds or inspect confirmation. If extraction fails, diagnose on train-only probe data and register a new version before any additional dev run. R65 tests H2 only; it does not count as H1 or H3 evidence.

The committed `experiments/r65_neural_to_rule/configuration_v1.json` freezes the original v1 model/generator configuration; its half-open range and distractor/query clarification was recorded before v1 generation. Version 2 in the later data-feasibility addendum is the active configuration after v1's data audit failure. Any further change must create a new protocol/config version and fresh data seed.

## Pre-generation implementation specification 001

Before any R65 data existed, the configuration was extended to fully determine table sampling, witness chain construction, relation-balanced distractor sampling, and per-relation positive/negative query selection. The ordered-pair-to-head map is made by permuting the 16 body pairs with seed 6517 and assigning four consecutive permuted pairs to each head ID 4–7. For each head, one of its four pairs creates a guaranteed witness using three entity IDs not used by the other three witnesses. Each graph adds exactly N/2 unique non-self-loop distractor edges for each base relation, excluding witness edges. One positive and one negative query are selected per head, then edge/query order is shuffled using the split RNG. This addendum resolves generator details before the first R65 data generation and changes no H, T, D, C, U, dataset counts, or evaluation boundaries.

## Data-feasibility adjudication and v2 preregistration

The first generated data (v1) failed its independent audit before any model fitting: 3,638/7,200 clusters had odd entity counts, so the integer `N/2` distractor rule yielded two fewer total edges than the frozen `2N+8` condition. An independent recount found exactly 3,638 odd-N rows, matching all audit failures; closure labels, split isolation, query balance, and confirmation sealing passed. Preserve v1 unchanged under `results/r65_neural_to_rule_h2_20261205_r1/attempt_001/`; do not fit a teacher to it.

Before regenerating any R65 data, protocol/configuration v2 changes the hidden-rule seed to 6520, train seed to 6521, development seed to 6522, and reserved confirmation seed to 6523. The entity-count draw is uniform over even integers only within the same half-open ranges: train `{16,18,20,22}`, development `{24,26,28,30,32,34,36,38}`, confirmation `{40,42,...,62}`. This makes exactly N/2 an integer for all clusters. The R-GCN architecture, teacher seeds, optimizer, sample/query counts, hidden-rule balance, extraction, decision thresholds, bootstrap, and split roles are unchanged. No v1 examples, fits, or scores are used. V2 generator and audit code plus this config are committed before v2 train/development data generation. Confirmation remains ungenerated.

## V2 data audit outcome (2026-12-06)

The even-node v2 generator was committed before execution. It produced 6,000 training and 1,200 development clusters; the independent v2 auditor reports PASS with zero errors and zero train/development entity overlap. All 16 rule pairs and balanced heads, the `2N+8` edge count, per-head query balance, and direct one-step closure labels pass. Confirmation was not generated. No teacher has been fitted; the next step is the registered 3-seed adequacy run on v2 only. Full hashes and audit are in `results/r65_neural_to_rule_h2_20261206_r2/`.

## V2 teacher adequacy outcome (2026-12-06)

The registered three R-GCN seeds score 78.792%, 79.500%, and 79.250% exact development query accuracy; train scores are 83.317%, 85.010%, and 85.210%. Each misses the frozen 95% teacher adequacy boundary. A supplemental 10,000-resample graph-cluster bootstrap gives per-seed intervals [77.948%,79.583%], [78.688%,80.281%], and [78.438%,80.042%]; the gate itself remains the preregistered per-seed point threshold. Independent replay of 28,800 saved development logits/predictions has zero mismatches. The R65 v2 outcome is `NOT_RUN_TEACHER_INADEQUATE`: no student extraction, retention comparison, serving benchmark, or confirmation generation occurred. These results and raw outputs are in `results/r65_neural_to_rule_h2_20261206_r2/`.
+
+## Next version boundary
+
+The current teacher uses graph-level relation aggregation without query-conditioned source/target marker features; inadequate endpoint discrimination is a plausible, not proven, explanation. A query-marked teacher must be preregistered as a new configuration with fresh oracle/train/development seeds and a new development set before fitting. R65 v2 development is closed to further architecture or optimizer selection. The R65 H2 objective remains active; teacher inadequacy is not an H2 failure and is not evidence against the marker-passing student.

## V3 preregistration boundary (2026-12-06)

After v2's teacher adequacy gate failed (78.792–79.500% versus 95%), v3 tests the explicit candidate that endpoint identities were introduced too late. A new two-layer query-marked R-GCN marks each query's source/target nodes before message passing; every query is a separate disjoint graph component. New seeds 6530–6532 and training seeds 41/53/67 are frozen in `configuration_v3.json`; v2 dev is closed and will not be reused. The v3 hypothesis is teacher adequacy only. If the gate passes, proceed with the frozen H2 extraction/evaluation gates; if it fails, record `NOT_RUN_TEACHER_INADEQUATE` and diagnose without confirmation data. See `R65_V3_QUERY_MARKED_TEACHER_PREREGISTRATION.md`.


### V3 data audit outcome (2026-12-06)

After preregistration commit `d4f6e72`, fresh v3 train/development data were generated with rule/train/dev seeds 6530/6531/6532. Independent v3 audit passes with zero errors on 6,000 train and 1,200 development clusters, validates edge/query/closure/split constraints and hashes, and confirms no confirmation data. Exact data and source digests plus audit are in `results/r65_neural_to_rule_h2_20261206_r3/`. Teacher fitting is next; adequacy and H2 remain NOT_RUN.


### V3 development H2 outcome (2026-12-06)

The query-marked v3 teachers pass their ≥95% adequacy gate at 99.979%, 99.948%, 99.979% on the independently audited 1,200-cluster dev set. The 16-rule extracted tables from each seed exactly match the diagnostic oracle; extracted-table student and O accuracy are 100%. Paired cluster-bootstrap CIs for teacher-minus-student accuracy are [-0.052, 0.000], [-0.104, -0.010], [-0.052, 0.000] pp. Batch-1 full-request throughput ratios are 14.40×, 14.08×, 15.30×; serialized table 129 bytes vs 530,469 bytes for three teacher checkpoints. Independent replay passes 28,800 predictions and route outcomes with zero errors. These are development results only on this synthetic task. Route-isolated streaming-worker peak RSS is 228,316–228,552 KiB for teacher and 9,600 KiB for student across seeds; isolated route memory is lower for student. Energy remains unmeasured. Confirmation is preregistered separately. V3 source, outputs and results are in `results/r65_neural_to_rule_h2_20261206_r3/`.


### V3 confirmation H2 outcome (2026-12-06)

The separately frozen confirmation protocol scores PASS. On 4,800 fresh entity-disjoint clusters / 38,400 queries, teacher seeds 41/53/67 score 99.958%, 99.945%, 99.964%; each extracted 16-rule student and O score 100%. Paired cluster-bootstrap 95% intervals for teacher-minus-student are [-0.0651,-0.0234], [-0.0781,-0.0339], and [-0.0573,-0.0182] pp. Student/teacher complete-request throughput ratios are 12.08×/12.58×/12.35×. Rule table size is 129 bytes vs 530,469 aggregate teacher checkpoint bytes. Isolated worker peak RSS is 9,600 KiB student vs 224,616–224,880 KiB teacher. Independent replay passes 115,200 teacher/student/O outputs; separate memory audit passes. This is a confirmed H2 transfer result on the registered synthetic non-recursive one-step task, not the overall goal: H1, simple-MLP H3, recursion/deeper proofs, natural-language extraction, and historical-cause claims remain open. See the detailed confirmation report at `results/r65_neural_to_rule_h2_20261206_r3/confirmation/README.md`. Next use a fresh registered scale-up study; do not reopen v3 confirmation.
