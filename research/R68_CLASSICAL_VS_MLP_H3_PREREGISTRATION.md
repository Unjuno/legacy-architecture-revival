# R68: marker-passing versus MLP on fresh relational programs (H3)

Status: **PREREGISTERED PROTOCOL; implementation and preflight remain to be completed.** Do not generate R68 study data until the full code/config/source manifest is committed. Overall goal remains ACTIVE.

## Question and scope

On fresh instances of the same bounded relation-composition workload, does an extracted classical one-step marker-passing executor outperform an adequately trained simple MLP at comparable predictive quality and serving resource cost? The unit is the complete query-answer route. This tests H3 only for the declared synthetic workload. H1 (representation intervention with a fixed classical mechanism), H2 transfer across workloads, natural-language extraction, and historical failure causation are separate questions.

The hypothesis is not that symbolic execution must win. If an adequate MLP ties or exceeds the classical route's serving performance under the frozen criteria, report that result and reject H3 for this workload.

## Frozen design proposal

- Program seeds: `{6713, 6733, 6761}`; model seeds: `{41,53,67}`. Program tables use the R65 v3 16-pair balanced sampler; each derived relation receives four ordered body-relation pairs.
- Per-program split RNG seeds are `10*program_seed + 1` train, `+2` development, `+3` confirmation. Generate fresh, entity-disjoint splits of 6,000 / 1,200 / 4,800 graph clusters per program, with eight balanced queries per cluster. Use PCG64. Confirmation is generated only after development adequacy gates and source hashes pass; commit its data and independent audit before scoring.
- Train the frozen query-marked width-64 R-GCN teacher from train rows and compile its 16 relation-pair probes into the classical table using the fixed R67 extractor. Train an MLP directly on the same train graph/query/label rows. Both receive the same relational graph, source/target entities, and queried derived relation. Neither runtime reads oracle tables or confirmation labels.
- Candidate MLP: query-conditioned path-feature encoder followed by a two-hidden-layer 64-unit ReLU MLP and scalar logit. For a query (s,h,t), its 16 binary inputs indicate whether a directed two-edge path from s to t exists for each ordered base-relation pair; four additional binary features encode h. The feature generator, padding/identity rules, training loss, optimizer, learning rate, epoch/batch schedule, initialization/shuffle seeds, determinism, and parameter count must be frozen and independently reviewed before data generation. No pretrained weights or attention.
- MLP: 20→64→64→1, ReLU hidden activations, binary cross-entropy with logits, Adam (lr 0.001, weight decay 0.0001, betas 0.9/0.999, epsilon 1e−8), batch 256 query rows, exactly 100 epochs, final epoch only, no early stopping. Use one CPU thread, deterministic algorithms, FP32, and initialization/shuffle seeds `{41,53,67}`. Freeze implementation and confirm parameter count before data generation.
- Teacher follows R67 v1 exactly: query-marked two-layer width-64 R-GCN, Adam lr 0.001, weight decay 0.0001, batch 16 clusters, early-stopping patience 8, max 80 epochs, seeds `{41,53,67}`. Extract each 16-rule table with the fixed 16 probes and max teacher logit.
- The MLP's path-feature construction is part of its serving cost. Measure JSON input, ID mapping, path-feature generation, model evaluation, and answer materialization end to end. For marker passing, measure JSON input, edge indexing, one-step closure and query answer materialization. Report load/startup separately; isolated RSS includes each route's deployable artifact and imports.

## Hypotheses and gates

**H3:** when both mechanisms meet the frozen adequacy/retention criteria on fresh confirmation data, marker passing achieves at least 2× MLP end-to-end throughput, no greater deployable artifact size, and no greater isolated peak RSS while remaining within 1 percentage point of MLP accuracy. A benchmark-specific FAIL is valid and does not reject classical architectures in general.

- **Development gate:** all teacher seeds ≥95% accuracy; extracted tables match all 16 registered probes; marker route ≥99% accuracy; each MLP seed ≥95% accuracy on independent dev. If MLP adequacy fails, H3 for that registered comparator is `NOT_RUN_MLP_INADEQUATE`; do not open confirmation labels or tune on dev. Teacher/extraction failure yields separately labeled `NOT_RUN`.
- **Confirmation quality:** per program and seed, marker accuracy ≥95%, MLP accuracy ≥95%, marker ≥ MLP − 1 pp; paired graph-cluster bootstrap 95% upper bound for MLP-minus-marker ≤1 pp. Use 10,000 draws with base seed `671314` plus `100*program_index + model_seed_index` (program seeds and model seeds sorted ascending), frozen in config before confirmation generation.
- **Serving efficiency:** per program/seed, marker/MLP complete-path throughput ≥2×; marker artifact bytes ≤ MLP deployable artifact bytes; marker isolated peak RSS ≤ MLP. Use CPU FP32, batch one, one thread, alternating order, warmup excluded, and paired graph-cluster timing summaries. Record hardware, clock/governor/affinity, backend and energy meter availability. No architecture claim from unlike backends.
- **Aggregate:** all registered programs × seeds must pass for family PASS. A hard gate violation after both routes meet adequacy is FAIL; boundary-crossing confidence intervals are UNCERTAIN; invalidity/inadequacy is NOT_RUN. Preserve each cell and attempt.

## H/T/D/C/U

- **H:** the compiled marker-passing executor retains MLP-level answer accuracy and is at least twice as fast with no greater deployable bytes or RSS across fresh sampled programs.
- **T:** independently generate/audit train/dev, fit teacher and MLP seeds, freeze and audit extracted tables, pass dev gates, generate a fresh confirmation set, score once, replay all outputs, bootstrap by graph cluster, and measure both full inference paths and isolated memory.
- **D:** frozen per-cell and all-program family gates above; no post-hoc threshold changes.
- **C:** task may be too simple for an MLP; query path features partially perform the reasoning before the MLP; graph entity count, feature generation, JSON parsing and Python implementation may dominate or favor one route; program seeds may not span meaningful rule structure.
- **U:** generated data only, one task family and one CPU backend; no natural language, recursion, continual updates, multi-hop closure, energy measurement or historical-cause inference.

## Integrity and implementation gates

Before data: define exact MLP inputs and path-feature computation, parameter count, training schedule and source hash; establish that marker and MLP receive equivalent graph/query/label information; audit oracle isolation and route boundaries; freeze generator, split seeds, thresholds, timing, memory, bootstrap and adjudication code; commit source/config hashes. Run temporary mechanics fixtures only, delete their outputs, and label them non-evidence. Generate/audit train/dev next and commit before fitting. Do not inspect confirmation until all eligible dev gates and all scoring/audit code are committed. Preserve failed attempts; never overwrite earlier results.

## Next-cycle sequencing

Implement and review the path-feature MLP and exact end-to-end cost accounting before registering data. If it is not a competent baseline at the frozen dev gate, choose a different lightweight comparator and write a new preregistration before confirmation generation. In parallel, the FAUSTUS-style semantic line begins with a primary-source, rights and task-provenance audit; no benchmark payload is accessed until the rights/task gate passes. R68 does not complete the overall research goal.

The frozen MLP contains **5,569 trainable parameters** (20×64 + 64, 64×64 + 64, and 64×1 + 1). The 16 path indicators are ordered lexicographically by `(body1, body2)` with IDs 0–3; the final four entries are one-hot for queried derived relation IDs 4–7. A flag is one iff at least one middle entity satisfies both directed edges `(source, body1, middle)` and `(middle, body2, target)`.
