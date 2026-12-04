# Research agenda

## Question

Were some classical AI mechanisms limited primarily by the difficulty of learning useful input, knowledge, or state representations? If modern representation learning removes that bottleneck, can those mechanisms provide competitive task quality at lower deployment cost?

Separate historical evidence from new experimental evidence. Do not infer historical causation merely from a positive modern experiment.

## Independent hypotheses

- H1: With the classical algorithm held fixed, a better learned representation improves task quality.
- H2: An attention-free deployment path, including new-input encoding, achieves noninferior task quality and lower end-to-end resource cost.
- H3: The classical mechanism offers a measurable advantage over a simpler non-attention alternative given comparable data and tuning budgets.

H1 does not imply H2 or H3. All claims are task- and environment-specific.

## Candidate register

| Candidate | Historical bottleneck to investigate | Execution mechanism | Risks remaining |
|---|---|---|---|
| FAUSTUS / marker passing | Acquisition and encoding of commonsense knowledge | Finite-state marker propagation plus agenda filtering | Branching, incorrect paths, graph size; source says propagation could be replaced by BFS or another equivalent search (§12, pp. 617–618) |
| SHRUTI | Whether learned knowledge construction can feed a bounded relational reasoner efficiently on present hardware; historical failure is not established | Synchrony-based binding, rule propagation, bounded multi-instantiation switch | Active-entity and per-predicate caps, parallel-hardware dependence, `O(k^2)` switch network factor, high-arity/multi-antecedent costs; 1994 CM-5 simulation demonstrated fast random-KB inference under specialized hardware |
| HDC/VSA | Feature encoding | Binary or vector algebra and similarity | Projection cost, dimension, interference |
| HRR | Learning structured representations | Circular convolution and correlation | Capacity, noise and numerical stability |
| Weighted finite automata (WFA) | Finding useful finite states | Weighted transitions | State explosion and long dependencies |

Candidates are not yet verified examples of historical failure caused exclusively by representation acquisition. Check the original papers, including alternative explanations and resource assumptions.

## Primary-source starting points

- Norvig (1989), *Marker Passing as a Weak Method for Text Inferencing*. https://doi.org/10.1016/0364-0213(89)90024-4
- Shastri and Ajjanagadde (1993), *From simple associations to systematic reasoning*. https://doi.org/10.1017/S0140525X00030910; Shastri (1993), formal SHRUTI tractability analysis: https://ijcai.org/proceedings/1993/0029.pdf (details in [source audit](R3_SHRUTI_PRIMARY_SOURCE_AUDIT.md)).
- Plate (1995), *Holographic Reduced Representations*. https://doi.org/10.1109/72.377968
- Kanerva (2009), *Hyperdimensional Computing*. https://doi.org/10.1007/s12559-009-9009-8
- West et al. (2022), *Symbolic Knowledge Distillation: from General Language Models to Commonsense Models*. https://aclanthology.org/2022.naacl-main.341/

This bibliography is a starting point, not a completed literature review. Record the source, page or section and interpretation for each specific historical claim.

## Roadmap

| ID | Study | Status |
|---|---|---|
| R0 | HDC digits pilot; audit, reproduce, match inference backends | Exact reproduction PASS on fixed split: all A–G predictions and metrics match; narrow result continues to favor MLP size/latency on digits; confirmation on a new split pending |
| R1 | Marker passing and learned knowledge extraction | Synthetic graph-quality screen PASS narrowly; shallow-tree H3-synthetic FAIL; HotpotQA title retrieval UNCERTAIN and slower; new synthetic surface-to-graph H1 screen FAIL (B−A target gain 0.0 pp, 95% CI [0,0], all positives missed); post-hoc full-cue rule reaches 100%, exposing weak A cue coverage; runtime unmeasured; real-data H1, H2, broad H3 and historical causation unresolved |
| R2 | WFA and state representation extraction | Exact scoring/reconstruction fixtures PASS; signed WFA L1 convergence PASS narrowly but scores are often negative; fresh-stream square-root QWA FAIL (0/20 convergent); direct stochastic-WFA Baum–Welch finite-sample study PASS narrowly; WikiText-2 H3 **FAIL** (4.2500 vs 2.0931 BPB; 5.35× faster); PG-19 long-book H3 **FAIL** (4.3252 vs 2.2019 BPB; 6.59× faster); both two-state byte-WFA screens have equal RSS and large quality gaps. H1/H2 and broader WFA claims remain unresolved |
| R3 | Rule reasoning (RuleTaker), SHRUTI and graph paths (bAbI) | Rule-reasoning scaffold **PASS_MECHANICS_ONLY** (72/72 exact deterministic parses), but **inadequate for confirmatory H1/H2** because parser A is ceiling. RuleTaker is the leading conditional H1/H2 candidate: official code is Apache-2.0, but separate dataset ZIP lacks an explicit license; third-party mirror declares Apache-2.0 without explaining the grant. No split examples accessed. bAbI Task 19 is rights-cleared for attributed reuse: recovered original v1.2 archive includes Facebook's CC BY 3.0 data license. Train/validation feasibility passes at 100% exact match for BFS and marker propagation; test remains closed. The two registered sparse-feature MLP adequacy screens fail: width 128 mean validation accuracy 36.7%, and the bounded width-256/512/1024 diagnostic reaches only 45.6% at width 1024. This MLP family is parked on this split; H3 remains NOT_RUN and test remains closed. |
| R4 | HDC/HRR for associative memory, binding and incremental knowledge | HRR one-hop associative retrieval H3 screen preregistered in [R4 plan](R4_HRR_ASSOCIATIVE_MEMORY_PLAN.md); confirmatory H3 **NOT_RUN**: MLP validation accuracy is 46.83% at 16 facts; validation-only expansion to 1,024 hidden units reaches 72.45%, below the fixed 95% comparator gate. No test split was generated. Test-free HRR capacity sweep finds increasing accuracy with dimension and decreasing accuracy with memory load across all three codebook seeds; 16-fact accuracy tops out at 90.8% averaged across seeds (D=2,048). This is a capacity characterization, not a comparative H3 result. |
| R5 | Cross-method comparison, scaling, OOD and resource measurements | Planned |

## Immediate next registered study

The WikiText-2 and PG-19 test sets are closed to further model selection. Do not tune either two-state WFA or its comparator against them. Both registered screens fail quality by more than 2 bits/byte despite measured throughput and serialized-table advantages; their results argue against continuing the same byte-WFA setup without a new representation hypothesis. The R3 mechanics scaffold confirmed the engine and schema but disqualified its own synthetic text from H1/H2: deterministic parser A is exact on all 72 records. RuleTaker remains the leading conditional H1/H2 candidate, but its official dataset ZIP has no explicit license; the [rights audit](R3_RULETAKER_DATA_RIGHTS_AUDIT.md) keeps all split examples out. bAbI Task 19 is now a rights-cleared **narrow H3 candidate**: the v1.2 archive was recovered from an Internet Archive capture of the original URL and contains Facebook's CC BY 3.0 data license. The [validation-only feasibility audit](../results/babi_task19_feasibility_20261204_r4/README.md) now records train/validation results; test remains closed. The separately registered [sparse MLP adequacy screen](R3_BABI_TASK19_MLP_ADEQUACY_PLAN.md) failed at 36.7% validation accuracy versus its fixed 95% gate. Its archive preserves all nine fits; no confirmatory H3 decision is justified and test remains closed. The one-time wider validation-only capacity diagnostic also failed (45.6% at width 1024); this MLP family is now parked on this split. R4 HRR comparator adequacy failed its fixed validation gate and its test split remains unopened. A separate capacity curve tops out at 90.8% average accuracy at 16 facts even at D=2,048; see the [R4 plan](R4_HRR_ASSOCIATIVE_MEMORY_PLAN.md) and preserved results. Do not train/evaluate a teacher on the ceiling-level R3 scaffold. Cross-method/OOD/resource synthesis is R5. Next candidate is a SHRUTI runtime audit, not a recovery-from-failure claim. Its primary-source audit now includes the 1994 CM-5 simulation: 32-node SPMD runs on random structured knowledge bases up to roughly 330k items, with sub-500-ms queries through depth 8 claimed; deep-query averages were based on as few as one answered query per point. The [marker-frontier mechanics screen](R3_SHRUTI_CM5_MARKER_MECHANICS_PLAN.md) reached 9,792/9,792 answer parity against an independent bottom-up oracle, and an independent trace audit validates all 9,792 rows, counters, markers, answers and archive hashes; this is mechanics-only, not performance evidence. The additive [audit](../results/shruti_cm5_marker_mechanics_20261204_r1/README.md) corrects the initial runner label. Next, expand semantics toward the historical multiple-instantiation and multi-antecedent mechanisms before any runtime study. This is not a CM-5 performance replication. A later runtime study must include full setup costs and separate algorithmic SPMD behavior from synchrony semantics. This does not convert synthetic findings into historical-causation claims.

R1's source-extracted implementation specification is in [R1_FAUSTUS_IMPLEMENTATION_SPEC.md](R1_FAUSTUS_IMPLEMENTATION_SPEC.md). Partial Figure-8/Table-2/Table-3 mechanics and agenda wiring are fixture-checked, but do not recreate full FAUSTUS/KODIAK semantics. The preregistered graph-shape study [R1_SYNTHETIC_RELATION_TASK_PLAN.md](R1_SYNTHETIC_RELATION_TASK_PLAN.md) is archived at [relation-task v2 results](../results/faustus_representation_pilot/relation_task_v2_20261203/README.md): oracle graph 100%, degraded graph 67.4%, paired difference 32.6 pp (stratified bootstrap 95% CI 32.0–33.1) on 810 paired synthetic base graphs. This supports only controlled graph-quality sensitivity on a generated task. An exploratory secondary search audit found exact endpoint parity between a Table-2-constrained BFS and marker passing on 1,620 records; exhaustive bounded walks agreed on 1,612 completed records and hit a fixed cap on 8. Operation scopes differ and no timing was measured. A second exploratory secondary analysis [found the depth-3 tree at 87.4% versus marker passing at 83.7%](../results/faustus_representation_pilot/tree_baseline_v2_20261203/README.md); marker-minus-tree was −3.7 pp (95% CI −4.9 to −2.5), so H3-synthetic FAILS on this target task. The [error audit](R1_TREE_BASELINE_ERROR_AUDIT.md) shows the gain came from 113 additional degraded positives matched to the inherited base label, offset by 53 N1 false positives; these 113 no longer had a marker-visible target candidate in the corrupted graph. Accuracy depends on evaluating recovery of the latent base relation, and does not equal proof support from the current graph. The analysis reuses the same viewed graphs, shares all path shapes across folds, and does not generalize to broad H3 or efficiency. Neither screen tests learned modern representation, H2, real-data performance, or historical failure causation. CLUTRR remains unadopted because of its NC license and unresolved linked-data provenance. The HotpotQA public-split exploratory pilot is archived in [the evidence-retrieval results](../results/hotpotqa_evidence_pilot_20261203/README.md); it evaluates only supporting-document selection, not learned extraction, full QA, H1/H2, or blind confirmation.

The §8.3 source audit is recorded in [R1_ANTIPROMISCUITY_SOURCE_AUDIT.md](R1_ANTIPROMISCUITY_SOURCE_AUDIT.md). Source-explicit eligibility gating and deterministic top-m selection passed hand-authored mechanics fixtures only. Corpus-backed cutoff/recall work is **PARKED / NOT_RUN** until a redistribution-compatible representative sample, operational marker-count definition, source-supported inference-class policy, and externally justified `m` protocol are established. This is not the next R1 priority; see [current status and resume procedure](STATUS.md).

CLUTRR's official paper, task splits, and rights are audited in [R1_DATASET_CANDIDATE_AUDIT.md](R1_DATASET_CANDIDATE_AUDIT.md). It was not downloaded or adopted: the official repository declares CC BY-NC 4.0, and linked template/data provenance remains unresolved. Its kinship rules do not map directly onto Norvig's KODIAK link labels. The revised synthetic protocol separates these semantics and now has the v2 graph-mechanics screen archived; neither that result nor earlier synthetic H1 screens count as learned extraction or real-data confirmation.

The [CodRED candidate audit](R1_CODRED_DATASET_AUDIT.md) finds strong real cross-document evidence annotations, but its Wikidata relation predicates do not directly map to Norvig's fixed KODIAK primitive links. The code repository's MIT license is not a dataset-wide grant; the paper identifies Wikipedia/Wikidata source terms and its repository notes that evidence files are not released there. Keep it conditional for a generic relation-extraction study pending exact artifact rights and a separately justified graph adapter. The next H1 screen is preregistered in [R1_SYNTHETIC_SURFACE_H1_PLAN.md](R1_SYNTHETIC_SURFACE_H1_PLAN.md): a project-authored, KODIAK-aligned surface-to-graph experiment, explicitly synthetic; it cannot establish real-language performance or historical causation.

The marker-proposer-to-agenda contract is checked in [R1_AGENDA_WIRING_PLAN.md](R1_AGENDA_WIRING_PLAN.md): provenance is retained, caller-keyed alternatives group by reference or relation slot, distinct keys remain separate, and singles are processed first. Automatic identity/key construction remains unresolved; no semantic conclusion follows from the mechanics fixture.

The singles-first state visibility adapter is recorded in [R1_AGENDA_STATE_UPDATE_PLAN.md](R1_AGENDA_STATE_UPDATE_PLAN.md). It lets caller-defined accepted facts reach later competition resolvers; actual KODIAK assertion and consistency semantics remain unimplemented.

Its ordering/parity mechanics are in [R1_AGENDA_STATE_PARITY_PLAN.md](R1_AGENDA_STATE_PARITY_PLAN.md); held Double Elaboration decisions are reported after ready resolvers and do not update caller state.

The proposal possibility filter contract is in [R1_CANDIDATE_FILTER_PLAN.md](R1_CANDIDATE_FILTER_PLAN.md). It separates caller-proven impossibility from later agenda checks and leaves unknown candidates explicit; no semantic filter is implemented.

Caller-ID fact-store insertion and contradiction callback mechanics are recorded in [R1_ACCEPTED_FACT_STORE_PLAN.md](R1_ACCEPTED_FACT_STORE_PLAN.md); identity, duplicate equivalence, and contradiction semantics still need a target knowledge representation.

The two-component Double Elaboration redundancy condition is tested over supplied IDs in [R1_DOUBLE_ELABORATION_REDUNDANCY_PLAN.md](R1_DOUBLE_ELABORATION_REDUNDANCY_PLAN.md); automatic semantic identity and agenda rejection remain unresolved.

The per-segment propagation loop's caller graph-builder contract is recorded in [R1_SEGMENT_LOOP_PLAN.md](R1_SEGMENT_LOOP_PLAN.md). Accepted facts are visible to later graph construction in a synthetic fixture; primitive-link compilation and marker persistence semantics remain open.

The generic end-of-text agenda drain for source Step 6 is registered in [R1_END_OF_TEXT_AGENDA_PLAN.md](R1_END_OF_TEXT_AGENDA_PLAN.md). It retains unresolved work and uses explicit project safety stops; terminal semantic policy remains unimplemented.

Double Elaboration sentence-boundary scheduling is separately recorded in [R1_SEGMENT_AGENDA_BOUNDARY_PLAN.md](R1_SEGMENT_AGENDA_BOUNDARY_PLAN.md): current-segment suggestions wait, prior-segment suggestions release, and terminal processing releases all pending rows. Segment indexing is caller supplied.

The exploratory natural-text pilot is archived in [HotpotQA evidence retrieval results](../results/hotpotqa_evidence_pilot_20261203/README.md), with its frozen task in [the preregistration](R1_HOTPOTQA_EVIDENCE_RETRIEVAL_PLAN.md) and interpretation in [the post-run audit](R1_HOTPOTQA_POST_RUN_AUDIT.md). It selects exactly two supporting document titles from ten distractor contexts for 5,899 bridge questions in a public validation split. Marker propagation beats BM25 on exact pair accuracy (+4.36 pp; paired 95% CI +2.66 to +6.05) but has lower title F1 and 2.79× higher median latency. The preregistered result is UNCERTAIN because the latency condition failed. It is not full QA or blind confirmation; H1, H2, learned extraction, broad H3, and historical causation remain unresolved.

`evaluate_segment_agenda` connects the partition to the state-aware agenda and retains full deferred rows; terminal leftovers are available for caller-controlled Step 6 draining.

No mandatory agent platform. Reward learning and neuromodulation are outside the research scope.


The follow-up [bank/switch screen](R3_SHRUTI_BANK_SWITCH_PLAN.md) has a partial r1 archive: k=8 matches full closure on all 144 seed/query pairs; lower k exhibits FIFO overflow losses (34/144 at k=1, 56/144 at k=2, 100/144 at k=4). The independent verifier confirms saved aggregates, but ordered ignored-event identities are missing, so the registered gate is UNCERTAIN / INCOMPLETE_ARCHIVE. The complete-ledger r2 omitted firing tuples and is also incomplete; r1 and r2 remain immutable, while r3 contains the full event ledger and passes independent verification. The complete-ledger r3 rerun passes independent verification for all event identities and 576 query records; see [r3 archive](../results/shruti_bank_switch_20261204_r3/README.md). The latest primary-source extract now identifies the actual SHRUTI-CM5 placement policy; the next study is the [mapping/traffic proxy](R3_SHRUTI_CM5_MAPPING_COST_PLAN.md). It distinguishes source-used random predicate/concept mapping from the report's co-location alternatives and records only logical work/messages. Do not infer hardware performance from these synthetic models.


The next registered SHRUTI study is the [KB-size scaling diagnostic](R3_SHRUTI_KB_SCALING_PLAN.md): hold a depth-4 target proof fixed while appending unrelated and target-adjacent distractors; compare indexed backward query work, unindexed rule scanning, and bottom-up closure. Preprocessing and query costs are separated. This tests a narrow source-inspired scaling implication on one CPU, not CM-5 performance or full H3.


The first KB-scaling run meets the operation-count gate but is **UNCERTAIN / INCOMPLETE_ARCHIVE**: per-query observed predictions and serialized index bytes were not saved, and the suite-wide RSS retains all inputs. Preserve its scaling evidence and report; a new complete r2 run is preregistered. Do not label this indexing comparison an architecture win.


The KB-scaling operation gate now passes on r2, but its measured route starts from in-memory theories rather than reading saved inputs. Preserve r2 as operation-count evidence, and complete the registered end-to-end cost boundary in r3 by measuring JSON serialization, file read/parse, indexing, closure, query and whole-suite memory separately. Do not use the unindexed scan as evidence of a neural architecture win.


The r3 KB-scaling run completes the saved-input path and passes the narrow operation-count gate. Its result supports predicate-index/query-direction behavior for synthetic disjoint distractors but includes no learned representation, tuned Datalog comparison or CM-5 SPMD. Next compare to a competent optimized lightweight symbolic baseline, then attach modern knowledge construction to a licensed real task. H1, H2 and final H3 remain open.


## Current bAbI comparator status (2026-12-04)

The train-only tree/forest adequacy screen is complete and fails its preregistered 95% gate: best grouped OOF exact accuracy is 20.86%, with a story-bootstrap interval of 20.02–21.71%. Independent model/prediction audit passes. Do not open the official validation/test members for this parsed-edge feature map and candidate family; further tree/forest capacity tuning on this same viewed OOF sample is not the next step. The broader project remains active. Pursue the existing SHRUTI runtime/mechanism source reconstruction and real-task candidate work, and for bAbI require a newly specified representation hypothesis before another comparator study. See the [full r3 report](../results/babi_task19_tree_adequacy_20261204_r3/README.md) and [frozen plan](R3_BABI_TASK19_TREE_ADEQUACY_PLAN.md).
