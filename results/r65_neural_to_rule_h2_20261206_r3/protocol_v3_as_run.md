# R65 v3 preregistration: query-marked R-GCN adequacy

Status: **PREREGISTERED; data not generated; no v3 fitting performed.** This version addresses one candidate failure mode observed in v2: node states were graph-level and unmarked, so endpoint identity was only introduced after message passing. It tests whether query-conditioned source/target markers improve teacher adequacy. It does not establish why v2 failed, does not test H1 or H3, and does not alter R65 v2.

## Hypothesis, test, decision, alternatives, uncertainty

- **H:** A two-layer R-GCN supplied with one-hot query-source and query-target node markers before message passing reaches at least 95% exact query accuracy on a fresh entity-disjoint development split for each of three training seeds.
- **T:** Freeze the model, generator, and config first; generate new train/dev clusters with independent seeds (rule 6530, train 6531, dev 6532; 6,000/1,200 clusters). Train three fixed seeds (41,53,67), width 64, Adam and early stopping on dev BCE exactly as config v3. For each query, replicate its graph as a disjoint component and mark the source and target nodes. Score all dev queries. Use the same data-level audit and a cluster bootstrap with 10,000 draws, seed 65321.
- **D:** Teacher adequacy passes only if every seed reaches >=95% exact development query accuracy. Otherwise record `NOT_RUN_TEACHER_INADEQUATE`; do not compile student tables, compare runtime, or generate confirmation data. If adequate, proceed under the already frozen R65 H2 transfer gates without tuning on v3 dev. No threshold is changed.
- **C:** Marker features could make endpoint roles visible but two message-passing layers may still fail to detect multi-path closure; model width, optimization, label construction, or graph density may dominate. A pass could be specific to synthetic one-step rules and would not validate natural-language extraction or general marker passing.
- **U:** Synthetic single-rule-family evidence only; three seeds share a task generator; no real data; query replication raises teacher train/inference compute. v3 tests teacher adequacy only until the frozen gate passes. The teacher/student runtime route and offline cost remain separate.

## Frozen implementation and boundary

- Data task and cluster counts follow v2, with fresh independent rule/train/dev seeds. Confirmation seed 6533 remains reserved and must not be generated unless the development gate passes.
- Four base and four derived relations; one balanced one-step relation composition per ordered base-relation pair; 8 queries per graph, balanced true/false; even entity counts; exact `2N+8` facts; independent closure audit.
- Query-marked node inputs are `[1, log1p(in/out degree for four base relations), source_marker, target_marker]`. Each graph is replicated once per query, preventing markers from leaking between queries. The teacher reads no oracle table.
- Two-layer directed R-GCN, relation-specific mean aggregation, root transform, ReLU; width 64; binary scorer over marked source/target states, their absolute difference/product, and derived-relation embedding; seeds 41/53/67; CPU, one thread; frozen optimizer and early-stopping settings in `configuration_v3.json`.
- R65 v2 data remain closed to architecture selection and are not reused. v3 results cannot be pooled with v2 as if they were one preregistered model.

## Provenance

Primary architecture references remain Schlichtkrull et al. (2018), DOI 10.1007/978-3-319-93417-4_38 / arXiv:1703.06103, and Norvig (1989), DOI 10.1016/0364-0213(89)90024-4. Query marking is a new experimental design choice, not a claim attributed to either source. Commit this protocol, config, generator, teacher, and independent data auditor before v3 generation.
