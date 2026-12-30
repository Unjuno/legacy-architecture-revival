# Controlled property-inheritance study: H1, H2, H3 preregistration 001

Registered 2026-12-08 after the Task 15 source-lineage audit. This is a **project-authored synthetic task inspired by the paper's Basic Deduction semantics**, not a reproduction of the bAbI v1.2 archive or of the historical bAbI generator. It must not be described as natural-language benchmark evidence. No registered dataset examples have yet been generated or scored; a later mechanics-only attempt used tiny temporary fixtures.

## Research question and hypotheses

The task composes two relation types: `instance_of(entity, category)` and `has_property(category, value)`. A question asks for the value inherited by an entity. A world has either 16 entities/8 categories/8 values or 64/32/32; every entity has one category and every category has one property, with unqueried/disconnected facts as distractors. Fact order and per-world IDs are randomized. The held-out sets include unseen pairings of otherwise seen entity/category/property symbols and separate held-out surface templates. Ground truth comes only from the frozen generator and an independently implemented exhaustive oracle.

- **H1:** With the graph-propagation executor fixed, a learned contextual fact-to-triple representation improves held-out exact answer accuracy over a frozen finite-grammar/lexical representation on unseen paraphrase families, without relying on oracle triples.
- **H2:** A modern-model route that extracts triples and compiles them into a sparse symbolic graph can preserve a qualified direct teacher's answer quality within 1 percentage point while reducing complete-path serving time by at least 2×, with no greater total resident artifact/index capacity or peak memory and no attention at serving. This is explicitly a **static-knowledge-base reuse** scenario: report one-time raw-text ingestion/compilation and amortize it over the registered query counts, while also reporting the full cost of every KB update. Do not generalize a reuse win to rapidly changing inputs.
- **H3:** Given the same exact structured graph and query, marker passing has at least 2× end-to-end query throughput versus a competent lightweight MLP at accuracy within 1 percentage point. The H3 lane does not use the H1/H2 text extractor and cannot be used as H1/H2 evidence.

## Conditions

- **A:** frozen finite-grammar/lexical fact parser → fixed marker-passing executor.
- **B:** frozen pretrained MiniLM-L6-v2 encoder (`sentence-transformers/all-MiniLM-L6-v2`, Hub revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`) with a train-only relation/span head → the same marker-passing executor.
- **C:** D's generated fact triples parsed against a frozen schema and converted once to a canonical sparse graph; a fixed query grammar and the marker executor answer subsequent queries without loading D. Report teacher extraction, schema rejection, and graph conversion errors separately.
- **D:** direct answer teacher `google/flan-t5-small` (Hub revision `0fc9ddf78a1e988dac52e2dac162b0ede4fd74ab`), also used for one-time graph extraction in C. It is a candidate teacher, not assumed adequate; H2 is `NOT_RUN` if the frozen development teacher-adequacy gate fails.
- **E:** exact-oracle triples → marker passing (diagnostic upper bound only; not a deployable quality result).
- **F:** a train-only lightweight text MLP/linear model directly answers from the same story and question.
- **G:** same structured graph/query as H3 input, scored by a train-only lightweight MLP against marker passing.

The pretrained models' public cards state Apache-2.0. The exact Hub revisions and `model.safetensors` LFS SHA-256 values are recorded in the [metadata preflight](../results/controlled_property_inheritance_preflight_20261208_r1/README.md). Their local file hashes, tokenizer/configuration hashes, code/runtime versions, and successful data-free load still must be recorded before any generated example is accessed. If either revision is unavailable, do not silently substitute another checkpoint; use `NOT_RUN_SOURCE_UNAVAILABLE` and record the blocking evidence.

## Data generation and access sequence

1. Freeze generator, independent oracle, surface-template inventory, split manifest, serialization, code and checksums before generation. The generator emits unique graph/query IDs, relation-level gold, proof edges, and answer labels; no uncontrolled external data or API is used.
2. Use five independent generator/model seeds. Training symbols are balanced; dev and confirmation use graph-disjoint worlds. Confirmation holds out both entity/category/property combinations and entire fact paraphrase families. Confirmation templates and composition cells are enumerated in the frozen manifest before data generation. Keep confirmation labels unread by training, model selection, and development tooling until the development gate passes.
3. Generate one training set and one development set only after a data-free budget profile and independent generator/oracle mechanics audit pass. H1/H2 development is one-shot; no template or threshold tuning on confirmation.
4. Confirmation may be generated and scored once only if all registered development adequacy checks pass. A failure blocks confirmation and is recorded as `NOT_RUN_INADEQUATE_DEVELOPMENT`.

The initial configuration target is 20,000 training worlds, 2,000 development worlds, and 5,000 confirmation worlds per seed, balanced across the two scales. Each world has one query per entity (16 or 64); Q cells subsample unique entities. H2 uses Q={1,4,16} queries per 16-entity static KB; H3 uses Q={1,4,16} for the small graph and Q={1,16,64} for the large graph. Amendment 001 records this query-count clarification and its consequence. The final world counts and crossed template/composition matrix must be frozen in a data-free amendment if budget or exact balance requires a change; no outcome data may be seen before that amendment. Maximum study budget: 21,600 process CPU-seconds and 12 GiB peak RSS on the available host. No GPU or paid external service is authorized. Offline model fitting/extraction and amortization scenarios are reported separately; full-path CPU, wall time, throughput, model/graph bytes, and isolated peak RSS are measured.

## Evaluation and decision rules

- Primary quality metric: exact answer accuracy per question, with graph/world-clustered paired bootstrap 95% CIs; also report triple precision/recall/F1, graph exact match, and per-template/per-composition strata. Use five seeds; preserve each seed result.
- **H1 development adequacy:** B has ≥95% mean answer accuracy and ≥90% in every seed on development. If not, H1 confirmation is `NOT_RUN_INADEQUATE_DEVELOPMENT`. On confirmation, H1 is supported only if B improves over A on held-out paraphrase/composition cells with a paired world-bootstrap 95% CI wholly above zero and B remains ≥95% mean / ≥90% each seed. Otherwise report `FAIL`, `UNCERTAIN`, or `NOT_RUN` according to the frozen evidence.
- **H2 teacher adequacy:** D must reach ≥95% mean answer accuracy and ≥90% in every development seed on the exact registered task. If it fails, H2 is `NOT_RUN_INADEQUATE_TEACHER`. If adequate, C must be within 1 percentage point of D by the paired 95% CI and achieve ≥2× complete-path throughput at every registered H2 query count (1, 4, 16), with no inference-time attention and total resident artifact/index capacity and RSS no greater than D. Report ingestion amortized across each Q plus a complete fresh-ingestion/update cost; no reuse scenario can omit the initial ingestion. A pass applies only to static-KB reuse at the specified Q values.
- **H3:** compare G with marker passing E on identical oracle-provided graph/query inputs at 16/8/8 and 64/32/32 node scales and the Q values specified above. H3 passes only if marker accuracy is within 1 percentage point of G by paired 95% CI and the lower 95% CI of the complete query-path speed ratio is ≥2× at every registered graph/query cell. Report graph construction/index costs and batch-one latency; no H1/H2 extraction result is attributed to H3.
- **O/E:** oracle representation is a diagnosis of executor/input ceilings, never practical model quality. Report accuracy, runtime, throughput, model and serialized graph capacity, peak RSS, operation counts, template-OOD and composition-OOD performance, with intervals and hardware/backend/precision/batch details. Energy is only reported if measured.

## C / U and limits

**C:** Results may reflect the small synthetic ontology, language template design, pretrained checkpoint knowledge, answer-space constraints, graph size, neural capacity, or the selected CPU backend. A positive result does not establish natural-text performance, broad semantic reasoning, historical failure cause, or superiority outside this task. A negative result does not reject the architecture family.

**U:** This preregistration freezes the research question and gates, but the exact template inventory, data generator, oracle code, model artifact hashes, and data-free runtime profile still need a separate pre-generation freeze. Until those files and independent audit are committed, no generated data or model experiment is authorized by this plan. Overall objective remains ACTIVE / NOT COMPLETE.

## Next step

Perform a data-free artifact/revision availability check and write the generator/template manifest plus independent-oracle specification. Then measure the exact CPU profile on one synthetic mechanics fixture without saving or scoring any train/dev/confirmation example. Amend counts only from that pre-data profile. Do not describe this experiment as reproduction of bAbI v1.2.
