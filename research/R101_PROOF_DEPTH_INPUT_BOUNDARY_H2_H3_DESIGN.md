# R101: proof-depth and input-boundary H2/H3 design proposal

Date: 2026-12-07. Status: **DESIGN PROPOSAL ONLY; not preregistered; no data/model run.** This proposal follows R65/R67/R70 and does not reopen their splits. It is intended for source review and pre-data design only. It does not authorize data generation, model fitting, or confirmation access.

## Why this is the next distinct test

R65, R67 and R70 provide reproducible positive evidence for compiling a teacher's behavior into tiny marker-passing tables, with R70 also passing against a direct small MLP. Their common task is a supplied structured graph with a nonrecursive one-step relation-composition program. Existing evidence therefore supports a conditional execution result, not the harder claim that compilation remains advantageous as proof depth grows. R101 targets that unresolved dimension and tests serialization cost only as a separate input-boundary sensitivity, while preserving separate H2 (teacher transfer) and H3 (classical versus lightweight neural executor) decisions.

## Questions and hypotheses

- **H2:** For a fixed, explicitly supplied rule program containing proof depths 1–4, can a query-marked teacher be compiled into a sparse rule table executed by a worklist/fixed-point engine that preserves answer quality and reduces complete-request serving cost?
- **H3:** On identical structured inputs, does the compiled classical route outperform a competent direct MLP route at the same proof-depth strata under the registered quality, latency, size, and memory criteria?
- **H3 mechanism control:** Does compiled-rule worklist execution improve on an independently implemented BFS/fixed-point join executor that returns the same closure? This is necessary before claiming a worklist-specific advantage; Norvig explicitly identifies BFS as a substitute for the different FAUSTUS marker mechanism.
- **Serialization-boundary diagnostic (not H1):** Does charging raw JSON parsing and canonicalization identically to every route change the H2/H3 result? The input already contains symbolic facts, so this does not test entity/relation acquisition and cannot be described as end-to-end NLP.

## T: proposed minimum design

Candidate formal language (must be mechanically reviewed before registration): binary path-composition rules only, `R_a(x,y) ∧ R_b(y,z) -> R_c(x,z)`, with a declared set of possible ordered body pairs and at most one consequent per pair (or an explicit `NO_RULE`). The relation dependency graph is acyclic; program families are balanced across shortest proof depths 1–4, include branching alternatives and distractors, and vary rule lineages. Cap relation vocabulary, graph size, and closure so an exact oracle is tractable. Split by program seed, rule lineage, and entity cluster; program/table templates cannot cross train/development/confirmation. A separate verifier uses relational joins and fixed-point iteration, not marker code, and checks all labels, shortest depths, and no-leak conditions.

This schema creates a finite probe-identifiability check. Let `P` be the finite set of relation symbols and `f: P×P → P ∪ {NO_RULE}` the frozen rule table. For every ordered pair `(a,b)`, make the isolated graph `x -a→ y -b→ z`, with three distinct opaque entities and exactly those two input edges, and query `R_h(x,z)` for every `h ∈ P`. The rule language must include no implicit inverse, symmetry, reflexivity, or other axioms. Under closed-world semantics and the one-head-or-none restriction, the label vector is one-hot for `f(a,b)` or all-zero for `NO_RULE`; therefore the complete probe-label set uniquely determines `f`. This is a proof about the task schema, not evidence that a trained teacher predicts those labels. Extraction is adequate only if teacher outputs recover every registered probe label exactly and the independent oracle confirms held-out graph closures, with the compiler itself never reading the oracle table. If probes are ambiguous, teacher outputs depend on surrounding graph context, or multiple heads are required, reject this candidate schema; do not patch rules from the oracle.

**Hard feasibility finding from source audit:** R67's current `one_step_closure` applies only ordered two-edge rules once, and its compiler accepts exactly a 4×4 probe matrix. Its frozen teacher has two message-passing layers. These implementations do not establish teacher or executor competence for shortest proof depth 3–4. R101 therefore cannot be implemented by merely reusing R67/R70 code and relabeling the task “deeper.” Before protocol registration, define and mechanically validate (i) a fixed-point worklist executor with fact deduplication and termination guaranteed by the acyclic predicate dependency graph, (ii) a compiler over all allowed body-pair probes with an explicit no-rule outcome, and (iii) a teacher whose graph receptive field covers the longest primitive-edge witness (not merely four layers by assumption). Add an equivalent BFS/fixed-point search route to establish whether compiled worklist execution itself helps; without it R101 only compares against an MLP. If the probe schema is not identifiable, the teacher misses any audit probe, or branching/cycles defeat the bounded runtime, reject or prospectively narrow the design. Do not use oracle rules to repair extraction.

**Historical-architecture boundary:** R101's rule-table compilation line is the R65/R67 synthetic relational executor, not Norvig's nine-state path-half recognizer/Collision proposer. Norvig (1989), Figure 8 and §8.2, recognizes selected path shapes with a finite-state marker and §12 explicitly allows BFS as an equivalent substitute. An iterative Datalog-style agenda may be a useful classical candidate, but unless it is separately source-mapped and compared with an equivalent BFS/search baseline, R101 cannot be presented as a revival or faithful extension of FAUSTUS. Keep its contribution labeled as a distinct classical graph-execution test.

## Environment snapshot for feasibility planning (2026-12-07)

Read-only environment inspection reports Python 3.12.14, Linux x86_64, five visible CPUs with a cgroup quota of 4 CPU-equivalents, cgroup memory cap 16 GiB, NumPy 2.3.5, and PyTorch 2.6.0 CPU-only (`cuda_available=False`). This is not a benchmark and no model was loaded or run for R101. It establishes that a small CPU-only data-free mechanics design is possible in principle; it does not estimate a training budget. A reproducible preregistration must still pin a dedicated dependency environment, measure only data-free mechanics cost, and set a run budget before any training data are emitted.

Comparison routes:

- **A:** direct execution from the authoritative registered rule table, using the proposed worklist/fixed-point engine; diagnostic upper bound on the executor with zero extraction error, not an operational learned route.
- **B:** query-conditioned small GNN teacher trained on fit examples and supplied structured facts; architecture, seed schedule and training schedule to be pinned in a future preregistration.
- **C:** deterministic compiler extracts a sparse rule table from B's pre-registered probes only. No oracle correction; output artifact is the only learned route state used at serving.
- **F:** directly supervised lightweight MLP on the same canonical fact/query representation; fit only on train and independently adequate on development.
- **G:** independently implemented BFS/fixed-point join executor over the same rule table and input graph; it shares no marker transition or agenda code and serves as the source-motivated search substitute.
- **O:** exact closure oracle from gold rules, diagnostic ceiling only.
- **A+ / B+ / C+ / F+ / G+:** identical raw-JSON parsing and canonicalization adapter prepended to each route; it performs no entity/relation recognition because the source is already structured. Its latency/memory is charged to all. This is only a serialization/input-boundary sensitivity control, not representation construction or evidence of semantic acquisition. Natural-language extraction remains outside this proposal.

The principal structured-route comparison starts with a parsed canonical record and measures graph indexing, query representation, proof execution and answer serialization. The separate `+` serialization sensitivity starts from raw JSON and charges parse/canonicalization identically to all routes. Artifact load/startup is separately reported. Offline teacher fitting, rule extraction, compiler work, and refresh costs are recorded and lifecycle break-even is reported as a sensitivity analysis; they do not replace serving gates.

## D: proposed outcomes (must be frozen before any data)

For each depth and each program/seed cell, report exact answer accuracy, proof-depth-stratified accuracy, uncertainty clustered by independently sampled program/entity lineage, complete-route latency distributions, throughput, artifact bytes, isolated peak RSS, and energy only if a physical meter is available.

- **H2 PASS:** B is adequate on development; C's confirmation accuracy is noninferior to B within 1 pp using a paired 95% cluster CI; C has at least 2× full-path throughput (CI lower bound ≥2), no larger inference artifact or peak RSS, and zero serving-time neural/attention calls. Apply separately to each depth and report familywise results; no pooling away a depth failure.
- **H3 PASS:** F is independently adequate on development; C is noninferior to F within 1 pp by the paired 95% cluster CI, and C meets the same 2× throughput, artifact-size, and RSS conditions. If F is inadequate, H3 is `NOT_RUN_INADEQUATE_BASELINE`, not a classical win.
- **H3 mechanism result:** First require C and G to match the exact closure oracle. If G also matches quality and is faster or smaller than C, do not claim a worklist-specific advantage even if C beats F. If C beats G, scope the claim to this frozen bounded rule language and the two implementations.
- **Serialization-boundary sensitivity:** Report H2/H3 decisions from parsed canonical records and from raw JSON with shared parsing/canonicalization charged. This changes only serialization boundaries; it does not test entity/relation extraction. If parsing cost dominates, state that the serving advantage does not carry across that input boundary. No gate changes after results.
- **Scope outcome:** If the extraction algorithm relies on oracle rules at runtime, uses depth labels unavailable to a deployable system, or compiles a lookup table proportional to the full graph/query universe, reject the claimed lightweight route and record the limitation.

Exact number of independent programs, clusters, seeds, CI method, proof-depth quotas, and all thresholds other than the existing provisional 1 pp/2× bars must be determined from a data-free power/feasibility analysis and frozen in a separate preregistration before generation. Do not borrow R65/R67/R70 opened data to tune these choices.

## C: alternatives and failure analysis

Potential outcomes include failure of the teacher at depth 3–4, extraction probes that do not identify composed rules, a compiled table whose size or runtime grows with depth, MLP parity or superiority, and a worklist advantage that vanishes once the shared serialization cost is charged. These can reflect a weak teacher, insufficient probe identifiability, representation mismatch, proof search branching, host/backend, or a true mechanism limit. Each must be separated with O, extraction-validity checks, depth-wise errors, and full-path timing; no single failure is automatically evidence of a classical limit.

## U: limits

This remains synthetic, symbolic-input work and cannot establish natural-language acquisition, H1, historical failure causes, open-world reasoning, contradictory knowledge handling, or energy superiority. “Depth 4” is a bounded proof workload, not general recursion. A positive result would extend the known conditional domain only. A negative result would bound the specified compiler/executor and teacher, not all marker-passing or FAUSTUS variants.

## Preregistration gate and next steps

1. Audit R65/R67/R70 source and artifacts to identify reusable mechanics versus shared implementation risks; do not rerun opened results.
2. Design a bounded worklist/fixed-point executor and independent exact closure oracle; prove termination and agreement on adversarial branching/cycle/negative fixtures.
3. Verify teacher receptive depth and extraction identifiability separately for every target rule shape; fail closed if probe responses do not uniquely determine the compiled program.
4. Run a data-free compute projection on the authorized CPU environment and choose sample counts/power analysis before registration.
5. Specify H2/H3 with identical input boundaries, comparator adequacy, independent auditing, multiple seeds and familywise confidence intervals. Keep the serialization-boundary diagnostic distinct from H1, and include the BFS/fixed-point comparator before any worklist-specific conclusion.
6. Only after clean commit and source review may an implementation amendment/registering protocol authorize fit/development generation. Confirmation remains sealed until per-depth development gates pass.

**Current decision:** R101 is a candidate design, not an experiment. H1/H2/H3 are `NOT_RUN`; no evidence is added to program results. Continue the overall project regardless of this candidate's outcome.
