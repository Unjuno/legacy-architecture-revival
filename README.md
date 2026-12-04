# Legacy Architecture Revival

**Can modern representation learning revive historically constrained, lightweight AI architectures?**

An open research log investigating whether classical computational mechanisms were limited by the difficulty of acquiring useful representations, rather than by their execution algorithms alone.

The project does not assume that classical approaches are superior. Modern models may be used offline to learn or extract representations; a successful attention-free replacement must process new inputs without a teacher model or hidden remote computation.

## Research questions

- **H1 — representation bottleneck:** Does changing only the input representation improve a fixed classical mechanism?
- **H2 — deployment efficiency:** Can an attention-free system retain task quality while reducing end-to-end resource use?
- **H3 — classical advantage:** Does the classical mechanism offer a measurable advantage over a simple modern non-attention baseline?

These are independent hypotheses. A positive result for H1 does not establish H2 or H3.

## Initial evidence

An exploratory CPU experiment on sklearn's 8×8 handwritten digits (450 test examples, three training seeds) found:

| System | Mean accuracy | Median latency, batch 1 |
|---|---:|---:|
| Raw binary HDC | 85.26% | 12.03 µs |
| Transformer representation + HDC | 96.44% | 309.90 µs |
| Distilled MLP + HDC | 96.07% | 18.54 µs |
| Transformer classifier | 96.67% | 273.49 µs |
| Distilled MLP classifier | 97.78% | 7.80 µs |

The result is consistent with a representation bottleneck in this particular HDC implementation. **The distilled MLP alone outperformed the HDC variants on this task.** The result is exploratory; noninferiority is not established, and the PyTorch/NumPy inference backend difference confounds the latency comparison. No peak memory or energy measurements were made. This experiment does not establish language-model equivalence or the historical causes of any architecture's decline.

## Research organization

- [Current research status and resume procedure](research/STATUS.md): authoritative live R1 evidence summary and next steps.
- [Research agenda](research/AGENDA.md): hypotheses, historical candidates and next studies.
- [R2 WFA literature and data-rights audit](research/R2_WFA_LITERATURE_AUDIT.md): primary spectral-learning papers, prior comparison gaps, WikiText-2 candidate rights, and next reproduction milestone.
- [R2 WFA exact mechanics fixture](results/wfa_mechanics_20261204/README.md): exact agreement between matrix evaluation and independent path sums for 127 strings; spectral learning and performance remain untested.
- [R2 WFA spectral reconstruction fixture](results/wfa_spectral_reconstruction_20261204/README.md): rank-2 Hankel/SVD reconstruction matches a known WFA across all 127 strings to 3.38×10⁻¹⁴ maximum absolute error; finite-sample learning and performance remain untested.
- [R2 finite-sample WFA study](results/wfa_finite_sample_20261204/README.md): narrow synthetic L1 convergence PASS, but learned signed WFA scores are negative on many strings and provide no useful probability/efficiency claim.
- [R2 square-root QWA validity study](results/wfa_qwa_fresh_sample_20261204/README.md): fresh preregistered run FAIL; all 20 lifted rank-3 fits are nonconvergent and cannot be normalized.
- [R2 probability-constrained WFA study](results/wfa_probabilistic_em_20261204/README.md): direct stochastic Baum–Welch fitting passes the known-source finite-sample criterion, with all 20 models normalized; NLP quality and efficiency remain untested.
- [R2 WikiText-2 byte-level LM result](results/wikitext_byte_lm_20261204/README.md): registered natural-text H3 screen **FAIL**; two-state WFA is 5.35× faster and much smaller, but loses 2.18 bits/byte to the 5-gram baseline (paired article-bootstrap 95% CI 2.147–2.217). Peak RSS ties. This is one narrow configuration, not a general WFA conclusion.
- [R2 PG-19 byte-level LM result](results/pg19_byte_lm_20261204/README.md): second registered natural-text H3 screen **FAIL** on 100 held-out books; WFA is 6.59× faster and much smaller, but loses 2.15 bits/byte (95% CI 2.124–2.171), with equal peak RSS. This replicates the quality/resource tradeoff on long books under a 16 MiB train sample, not across all WFAs.
- [R2 WikiText-2 byte-level LM protocol](research/R2_WIKITEXT_CHARACTER_LM_PLAN.md): frozen comparison of a two-state stochastic WFA with a byte 5-gram modified Kneser–Ney baseline.
- [R2 PG-19 byte-level LM result](results/pg19_byte_lm_20261204/README.md) and [registered long-book protocol](research/R2_PG19_SCREEN_PLAN.md): reproducible bounded-train comparison and H3 decision.
- [SHRUTI-CM5 marker-frontier mechanics plan](research/R3_SHRUTI_CM5_MARKER_MECHANICS_PLAN.md): preregisters a small synthetic answer-parity screen for a restricted integer-marker/frontier subset against an independent bottom-up Horn oracle. It is explicitly mechanics-only, not a CM-5 reproduction or performance test.
- [R3 SHRUTI primary-source audit](research/R3_SHRUTI_PRIMARY_SOURCE_AUDIT.md): the IJCAI-93 formal analysis restricts its knowledge-base-independent complexity claim to balanced rules and threaded proofs (`V·|I|^V·d`), and gives a lower-bound argument outside that class under linear space. A 1994 primary report documents a prior CM-5 SPMD implementation on random structured knowledge bases up to roughly 330k items, with sub-500-ms queries through depth 8; deepest-query averages are weakly sampled. This is specialized-hardware feasibility evidence, not a historical failure-cause or current-efficiency result. The CM-5 used integer marker phases and asynchronous active-message frontiers rather than explicit neuronal oscillation. A restricted mechanics screen is now preregistered; it does not claim performance replication.
- [SHRUTI-CM5 mapping/traffic proxy plan](research/R3_SHRUTI_CM5_MAPPING_COST_PLAN.md): the official 1994 report's actual random predicate/concept assignment and rule placement are separated from its co-location alternatives. The next synthetic diagnostic measures logical partition load and cross-owner messages only; it makes no wall-time or architecture-speed claim.
- [SHRUTI-CM5 mapping/traffic proxy r2 result](results/shruti_cm5_mapping_cost_20261204_r2/README.md): independent audit passes all 92,160 query traces and the registered 60/60 synthetic load/traffic tradeoff. Random placement balances better than component co-location in this generated workload, while degree-greedy balances best. No runtime or CM-5 speed advantage was measured; r1's audit failure remains preserved.
- [SHRUTI multi-antecedent join plan](research/R3_SHRUTI_MULTIANTECEDENT_JOIN_PLAN.md): tests the source-described `O(k^m)` bank-combination cost against an indexed data-structure transformation on 150 synthetic rule-matching cells. The registered study reports exact-match auditing and operation counts, not speed or full SHRUTI performance.
- [SHRUTI multi-antecedent bank-matching result r1](results/shruti_multiantecedent_join_20261204_r1/README.md): final independent audit passes all 150 cells. Sparse bank joins need fewer indexed partial extensions than exhaustive `k^m` enumeration, while dense joins produce all `k^m` derivations. This is a bounded operation-count result; it does not establish runtime advantage.
- [SHRUTI `k1 × k2` phase/bank diagnostic r3](results/shruti_k1_k2_phase_bank_20261204_r3/README.md): 75 synthetic cells pass the final independent audit. Phase IDs are injective; answer coverage is complete at `k2≥k1`, and each lower-capacity loss has an overflow witness. This only validates the finite model; the first two implementation attempts and failed audits are preserved in the commit history and r2 archive. No efficiency, H1/H2/H3, or CM-5 result follows.
- [SHRUTI end-to-end multi-argument query plan](research/R3_SHRUTI_END_TO_END_QUERY_PLAN.md): preregisters a 50-cell, 5,000-query comparison of a marker/bank executor with an indexed relational baseline, including the full load/build/query path.
- [SHRUTI end-to-end query result r1](results/shruti_end_to_end_query_20261204_r1/README.md): all answers pass the independent exhaustive oracle; operation counts tie, query timing is inconclusive, and marker load/build/first-query is slower. The timing interval is post-run exploratory because its bootstrap unit was not preregistered. No confirmed efficiency or H1/H2/H3 claim.
- [SHRUTI query scale-up confirmation](results/shruti_query_confirmation_20261204_r1/README.md): independent verification passes 40 cells and 20,000 queries, but the registered single-host efficiency screen FAILS: phase-coded complete-path latency is 15.5% slower (95% seed-cluster CI 8.2–22.8% slower), with tied operation counts. This is not source-faithful SHRUTI or broad H3 evidence.
- [SHRUTI query scale-up protocol](research/R3_SHRUTI_QUERY_CONFIRMATION_PLAN.md): preregistered the workload and seed-cluster bootstrap before collecting these confirmation outcomes.
- [R3 RuleTaker-style H1/H2 plan and amendment](research/R3_RULE_REASONING_REPRESENTATION_PLAN.md): source/rights audit and independent hypotheses for teacher-derived symbolic representations feeding a fixed rule engine. Its first scaffold has been disqualified from confirmatory H1/H2 because the deterministic parser is at ceiling.
- [R3 synthetic mechanics scaffold](results/rule_reasoning_scaffold_20261204/README.md): 72 generated theories, exact deterministic parser recovery and two independent closure implementations agree. This is mechanics-only; teacher/student training and H1/H2 are **NOT_RUN**.
- [bAbI Task 19 audit and feasibility plan](research/R3_BABI_TASK_AUDIT.md): the original v1.2 tarball was recovered through Internet Archive; its embedded Facebook, Inc. CC BY 3.0 data license is preserved with the 15.7 MB source archive under [data/third_party/babi_v1.2](data/third_party/babi_v1.2/README.md). The Facebook dataset card and loader independently declare CC BY 3.0. The registered validation-only audit parsed train/validation and achieved 100% exact-match with BFS and marker propagation; corrected end-to-end validation means are 21.78 µs and 22.29 µs respectively, (the separate test was later opened once under H3). See the [feasibility protocol](research/R3_BABI_TASK19_FEASIBILITY_PLAN.md), [feasibility runner](experiments/babi_task19/README.md), [corrected feasibility results](results/babi_task19_feasibility_20261204_r4/README.md), and the separately registered [MLP adequacy screen](research/R3_BABI_TASK19_MLP_ADEQUACY_PLAN.md) with its [runner instructions](experiments/babi_task19/mlp_adequacy.md). That fixed-gate screen failed: sparse-feature MLP validation exact match averaged 36.7% against the 95% comparator-adequacy threshold; all nine fits and predictions are archived in [the result report](results/babi_task19_mlp_adequacy_20261204_r3/README.md). H3 remains NOT_RUN and test is closed; the one-time width/iteration expansion reached only 45.6% mean validation accuracy and this MLP family is parked on this split.
- [RuleTaker release and mirror rights audit](research/R3_RULETAKER_DATA_RIGHTS_AUDIT.md): official code is Apache-2.0, but the linked data ZIP has no explicit license notice; the third-party HF card declares Apache-2.0 without explaining the grant. No split examples were accessed; RuleTaker is conditional pending a clear data grant.
- [bAbI Task 19 tree/forest comparator adequacy r3](results/babi_task19_tree_adequacy_20261204_r3/README.md) and [preregistered protocol](research/R3_BABI_TASK19_TREE_ADEQUACY_PLAN.md): train-only grouped OOF tree/forest models top out at 20.86% exact match against a frozen 95% adequacy gate; independent audit passes all 72,000 predictions. This rejects the current sparse parsed-edge feature map as an adequate comparator, not the mechanism in general. Validation/test remained closed for the tree screen; the separate H3 test was later opened once under its own protocol.
- [R4 HRR capacity plan](research/R4_HRR_CAPACITY_PLAN.md) and [capacity result](results/hrr_capacity_20261204/README.md): test-free dimension/load curve over 90 cells and three codebook seeds.
- [R4 HRR associative-memory preregistration](research/R4_HRR_ASSOCIATIVE_MEMORY_PLAN.md) and [runner](experiments/hrr_memory/README.md): confirmatory H3 is NOT_RUN because the MLP reaches only 72.45% on validation at 16 facts after a validation-only widening; its fixed adequacy gate is 95%, and no test split was generated. A separate test-free HRR capacity study shows 16-fact accuracy averaging 64.1% at D=128 and 90.8% at D=2,048, and all three codebook seeds reproduce the expected dimension/load trends; it is not an H3 comparison.
- [CLUTRR candidate audit](research/R1_DATASET_CANDIDATE_AUDIT.md): relation-reasoning task fit, split design, license and provenance decision.
- [CodRED candidate audit](research/R1_CODRED_DATASET_AUDIT.md): a conditional cross-document relation-extraction candidate; its Wikidata predicate labels do not directly implement KODIAK primitive links.
- [Synthetic relation-task plan](research/R1_SYNTHETIC_RELATION_TASK_PLAN.md): frozen graph-shape protocol; no language or real-data claims.
- [Synthetic surface-to-graph H1 plan](research/R1_SYNTHETIC_SURFACE_H1_PLAN.md): registered before implementation; finite project-written KODIAK-link statements, template-held-out learned graph extraction, H1-synthetic only.
- [Synthetic surface-to-graph H1 result](results/faustus_surface_h1/run_20261204_rerun1/README.md): the learned extractor missed all positive multi-edge paths; its preregistered target-accuracy comparison is FAIL, with a post-hoc full-cue diagnostic exposing weak rule-baseline coverage.
- [R1 synthetic relation-task result](results/faustus_representation_pilot/relation_task_v2_20261203/README.md): 810 paired graphs, archived raw candidates and reproduction instructions.
- [R1 post-run control and claim audit](research/R1_SYNTHETIC_RELATION_TASK_V2_AUDIT.md): H/T/D/C/U interpretation, comparison-group coverage, and missing cost measurements.
- [R1 BFS/search comparison](results/faustus_representation_pilot/bfs_baseline_v2_20261203/README.md): exhaustive bounded paths, pattern-pruned BFS, and marker endpoint parity on the archived graph set.
- [R1 shallow-tree baseline](results/faustus_representation_pilot/tree_baseline_v2_20261203/README.md): three seed-held-out folds against a stump and depth-3 tree; includes the negative H3-synthetic result.
- [R1 tree-baseline audit](research/R1_TREE_BASELINE_AUDIT.md): H/T/D/C/U, feature and cost limits, and claim boundary.
- [R1 tree error and label audit](research/R1_TREE_BASELINE_ERROR_AUDIT.md): error concentration, latent-label interpretation, and seed/path-shape variation.
- [HotpotQA candidate audit](research/R1_HOTPOTQA_DATASET_AUDIT.md): redistribution terms, fit for a natural-text evidence-routing pilot, and comparison with alternatives.
- [HotpotQA evidence-retrieval protocol](research/R1_HOTPOTQA_EVIDENCE_RETRIEVAL_PLAN.md): preregistered exploratory comparison of title-link marker propagation with BM25.
- [HotpotQA pilot results](results/hotpotqa_evidence_pilot_20261203/README.md): canonical run, reproduction, checksums, and claim boundary.
- [HotpotQA post-run audit](research/R1_HOTPOTQA_POST_RUN_AUDIT.md): frozen decision rule, seed deviation, and interpretation.
- [HotpotQA pilot runner](experiments/hotpotqa_evidence_retrieval/README.md) and [independent verifier](scripts/verify_hotpotqa_evidence.py).
- [Experimental protocol](research/PROTOCOL.md): controls, measurements and falsification criteria.
- [HDC digits pilot](experiments/hdc_digits/README.md): reproduction instructions.
- [HDC digits exact reproduction](results/hdc_digits_reproduction_20261204/README.md): all 9,450 A–G clean predictions match the historical archive; includes a retained failed launcher attempt, fresh run, and independent comparison verifier.
- [HDC reproduction verifier](scripts/verify_hdc_reproduction.py): compares historical and reproduced split identity, all clean predictions and recorded metrics, and archive checksums.
- [Results](results/README.md): evidence register and limitations.
- [Marker passing synthetic pilots](results/marker_passing_pilot/README.md): non-confirmatory traversal mechanics and search diagnostics.
- [FAUSTUS implementation specification](research/R1_FAUSTUS_IMPLEMENTATION_SPEC.md): source-transcribed mechanics and implementation limits.
- [Partial path recognizer](experiments/faustus_minimal/README.md): 1989 Figure 8/Table 2/3 recognition and collision-proposal fixtures.
- [Partial agenda policy](experiments/faustus_minimal/AGENDA.md): caller-parameterized selection rules and limits.
- [Agenda mechanics plans](research/R1_AGENDA_WIRING_PLAN.md): candidate grouping, state visibility, terminal draining and partial-agenda limits.
- [Antipromiscuity source audit](research/R1_ANTIPROMISCUITY_SOURCE_AUDIT.md): source-explicit gate rules and unresolved corpus/m selection.
- [Segment agenda boundaries](research/R1_SEGMENT_AGENDA_BOUNDARY_PLAN.md): caller-indexed Double Elaboration holds and release.
- [Representation intervention](experiments/faustus_minimal/representation_intervention.py): synthetic graph-quality H1 screening.
- [Representation error ablation](experiments/faustus_minimal/representation_error_ablation.py): deletion, relabeling and distractor sensitivity.
- [Marker-passing archive verifier](scripts/verify_marker_passing_archive.py): validates saved checksums/counts/predictions and regenerates the two search-audit query sets for independent gold-label checks.
- [R1 relation-task archive verifier](scripts/verify_relation_task_v2.py): independently regenerates Double-Elaboration candidates from raw graphs and checks predictions, edge metrics, strata, summary and checksums.
- [R1 relation-task runner](experiments/faustus_minimal/relation_task_v2.py): independently checks Table-2 patterns before generating the locked synthetic screen.
- [R1 graph-search baseline](experiments/faustus_minimal/bfs_baseline_v2.py): searches archived edge sets with exhaustive bounded walks, regex-pruned BFS, and combined marker passing.
- [R1 search archive verifier](scripts/verify_bfs_baseline_v2.py): recomputes methods and work counts from the archived inputs and checks outputs/candidate sets.
- [R1 tree archive verifier](scripts/verify_tree_baseline_v2.py): checks input hashes, recomputes features, evaluates saved tree structures and verifies OOF predictions and summaries.
- [Search baseline audit](experiments/marker_passing_pilot/run_search_baseline_audit.py): compares exhaustive, FIFO/LIFO, layer-set, and label-indexed exact search.
- [Table 3 collision audit](experiments/faustus_minimal/collision_filter_audit.py): checks exact candidate equality and compatible-pair filtering versus all-pairs enumeration.
- [Combined DFA audit](experiments/faustus_minimal/combined_dfa_audit.py): compares the Figure 8 recognizer with five disjoint Table 2 path DFAs on the same synthetic graphs.
- [Fixed cutoff audit](experiments/faustus_minimal/fixed_cutoff_audit.py): measures a simplified marker-count cap's candidate-volume/known-witness tradeoff.
- FAUSTUS component fixtures: `python scripts/verify_faustus_minimal.py`, `python scripts/verify_faustus_agenda.py`, `python scripts/verify_faustus_agenda_wiring.py`, `python scripts/verify_faustus_agenda_state.py`, `python scripts/verify_faustus_candidate_filter.py`, `python scripts/verify_faustus_antipromiscuity.py`, `python scripts/verify_faustus_fact_store.py`, `python scripts/verify_faustus_segment_runner.py`, `python scripts/verify_faustus_segment_agenda_boundary.py`, and `python scripts/verify_faustus_end_of_text.py`; `python scripts/verify_faustus_pipeline.py` checks the integration fixture.

## Current research status

The first SHRUTI marker-frontier mechanics screen reached 9,792/9,792 answer parity, and an independent trace audit confirms all 9,792 rows, counters, markers, oracle answers and archive hashes. This is a mechanics PASS only; it is not a CM-5 reproduction or efficiency result. See the additive [result audit](results/shruti_cm5_marker_mechanics_20261204_r1/README.md). This restricted single-process abstraction is not a CM-5 reproduction or efficiency result. An independent trace verifier confirms all 9,792 rows, counters, markers, oracle answers and archive hashes. This is a restricted mechanics result, not a CM-5 reproduction or efficiency result; next, expand semantic coverage before measuring runtime.

See [research/STATUS.md](research/STATUS.md) for current evidence and next steps. The historical HDC digits pilot reproduces exactly, but MLP baselines remain smaller and faster on that fixed task. R1 includes a narrow synthetic graph-quality pass, a tree comparison favoring the tree, slower/uncertain HotpotQA retrieval, and a failed synthetic surface-to-graph H1 screen. R2 signed WFA estimation meets a narrow synthetic L1 criterion while producing negative scores; fresh square-root QWA fails to converge; direct stochastic WFA fitting passes its known-source criteria. Two natural-text byte-WFA comparisons are 5.35× and 6.59× faster with much smaller tables, but fail quality by wide margins and tie in peak RSS. R3 synthetic extraction is not confirmatory because its deterministic parser is already at ceiling; RuleTaker data rights remain unresolved. On licensed bAbI Task 19, sparse MLP/tree and GRU comparators fail adequacy, while a width-128 R-GCN reaches 100% on validation. The separately preregistered test comparison then finds marker, BFS and R-GCN all at 100%, with marker 20.20× faster than R-GCN (story-cluster 95% CI 19.67–20.67) and lower process RSS. This is a narrow Python-marker versus PyTorch-CPU implementation result, not backend-neutral architecture evidence; see [the full report](results/babi_task19_h3_rgcn_20261204_r1/README.md). The test is closed to further selection. R4 HRR reaches only its validation gate; the MLP comparator remains below the 95% adequacy threshold, so H3 is NOT_RUN there. H1/H2 and historical causes remain unresolved. The overall research goal remains active.

## Scope and status

Priority: marker passing, SHRUTI, HDC/VSA, holographic reduced representations and weighted finite automata. Historical failure explanations must be checked against primary sources rather than assumed. Reward learning and neuromodulation are outside the scope.

Work in progress. Negative results are retained alongside positive findings. CLUTRR is not adopted due to NC licensing and unresolved linked-data provenance. The synthetic relation-task and tree-baseline screens do not count as real-data evidence. The HotpotQA evidence retrieval study uses a public validation split and does not count as blind confirmation or full QA. License terms have not yet been selected; public visibility does not imply an open-source license.

## 日本語

現代の表現学習・知識抽出を用い、過去に表現構築が困難だった軽量な計算機構を再評価する公開研究です。推論機構を固定した比較実験と、アテンションなしの運用時の性能・計算コストを検証します。否定的な結果も公開し、古典的手法の優位性を前提としません。


SHRUTI's separate finite bank/switch mechanics screen now independently verifies the expected capacity pattern: exact answers are 34/144 (k=1), 56/144 (k=2), 100/144 (k=4), and 144/144 (k=8) across three synthetic theories. This first run is **UNCERTAIN / INCOMPLETE_ARCHIVE** because it omitted ordered ignored-event identities; a complete-ledger rerun is preregistered, with no circuit-fidelity or runtime claim; see [the result archive](results/shruti_bank_switch_20261204_r1/README.md).


The complete-ledger SHRUTI bank/switch screen now passes independent verification on all 576 query predictions and event ledgers. Exact agreement with the full-capacity closure rises with bank count (34/144 at k=1 to 144/144 at k=8). Earlier incomplete archives remain preserved. The result verifies only toy finite semantics, not circuit fidelity or efficiency; see [r3 report](results/shruti_bank_switch_20261204_r3/README.md).


The next registered SHRUTI experiment isolates knowledge-base-size scaling on a modern single CPU: a fixed-depth query under growing unrelated and target-adjacent distractors, comparing indexed backward search, full rule scanning, and bottom-up closure with preprocessing costs reported separately. This is a narrow algorithmic diagnostic, not a CM-5 replication; see [the preregistration](research/R3_SHRUTI_KB_SCALING_PLAN.md).


The first preregistered KB-scaling run shows stable indexed candidate examinations on disjoint distractors (80→80) while the unindexed scan grows 15,589.66×. It is **UNCERTAIN / INCOMPLETE_ARCHIVE** because it did not preserve explicit predictions or serialized index sizes; see [the report](results/shruti_kb_scaling_20261204_r1/README.md). r2 passes its narrow candidate-examination gate, but remains incomplete for end-to-end input costs because it does not read saved KB JSON; see [the r2 report](results/shruti_kb_scaling_20261204_r2/README.md). r3 now measures this path: the 61.4 MB KB suite takes 0.81 s to write and 1.68 s to read/parse; see [the r3 report](results/shruti_kb_scaling_20261204_r3/README.md). The narrow operation-count gate passes, but modern representation transfer and tuned lightweight baseline comparison remain open.


The completed r3 scaling diagnostic includes generation, saved JSON write/read+parse, index/closure setup, query costs and checksums. It passes only the narrow synthetic operation-count hypothesis; it does not establish the full Legacy Architecture Revival objective.


## New R6 result: RETE/TREAT update matching

A preregistered synthetic update diagnostic found exact answers and large latency gains over an indexed full-recompute matcher: 14.45× for a RETE-style mechanism and 10.36× for TREAT-style (five-seed bootstrap intervals exclude 1). Both methods retained more serialized state; RETE-style peak RSS was 128 KiB higher. The registered joint efficiency criterion therefore **FAIL_NARROW_SCREEN**. This is restricted Python evidence, not a full OPS5 replication, modern representation transfer, or proof of historical failure causes. The failed first runner and timing-contaminated second run are preserved. See [the r3 archive](results/rete_treat_update_20261204_r3/README.md), [preregistered plan](research/R6_RETE_TREAT_UPDATE_PLAN.md), and [ProofWriter rights audit](research/R6_PROOFWRITER_RIGHTS_AUDIT.md). The overall research goal remains active.


## R6b result and next study

The [RETE/TREAT scale and locality sweep](results/rete_treat_update_sweep_20261204_r1/README.md) passed independent prediction audit and found six small-scale method/regime cells that meet the registered H3 speed/memory gate. All large-scale cells fail the memory conjunction despite latency gains. This is conditional synthetic evidence, not H1/H2 or the overall goal. Next, proceed from the [R7 offline-teacher candidate audit](research/R7_HOTPOTQA_TEACHER_CANDIDATE_AUDIT.md) toward a preregistered H1 extraction study; Task 19 test has now been used once under the frozen H3 protocol and is closed to further selection. Overall research goal remains active.


## Current next study

R6b is archived and pushed; its conditional H3 result does not complete the overall research goal. The registered [attention-free bAbI GRU comparator adequacy screen](research/R3_BABI_TASK19_GRU_ADEQUACY_PLAN.md) has now failed its fixed 95% gate: width 256 reaches 21.0% mean validation exact accuracy. The independent audit passes; Task 19 H3 is now PASS for the narrow marker/R-GCN comparison, with the test closed to further selection. The GRU and earlier sparse MLP/tree families are parked on this viewed split; their failures do not establish a classical advantage. The preregistered width-128 relational GCN comparator now passes validation at 100% across three seeds; independent audit passes all 3,000 predictions. Its archive is in [results](results/babi_task19_rgcn_adequacy_20261204_r3/README.md). This was comparator adequacy only; its test was later used under the separate H3 protocol. A separate [matched complete-path H3 protocol](research/R3_BABI_TASK19_H3_RGCN_CONFIRMATION_PLAN.md), coordinator, and independent verifier have been prepared; the protocol and code must be committed cleanly before test access. The frozen comparison is **H3_PASS_NARROW_SYNTHETIC_TASK**: marker, BFS and R-GCN each score 100% on 1,000 test questions; marker is 20.20× faster end-to-end than R-GCN (story-cluster 95% CI 19.67–20.67) and uses lower peak RSS. The independent audit passes. This is a Python-scalar vs PyTorch CPU implementation result, so framework overhead may contribute; it is not general or backend-neutral architecture evidence. The test is closed to further selection. See the [complete archive](results/babi_task19_h3_rgcn_20261204_r1/README.md) and [R-GCN adequacy plan](research/R3_BABI_TASK19_RGCN_ADEQUACY_PLAN.md). The [R7 synthetic extraction H1 study](research/R7_SYNTHETIC_EXTRACTION_H1_PLAN.md) and follow-up [R7b REBEL protocol](research/R7B_REBEL_EXTRACTION_H1_PLAN.md) have now reached candidate validation gates. FLAN-T5-small produced 0/20 valid structured outputs. REBEL parsed all 1,377 validation sentences but mapped-triple precision/recall were 0.796/0.863, below the frozen 0.90 gates; its executor answer accuracy was 0.680 versus A/O 1.000. The R7 test remains unscored and confirmatory H1 is NOT_RUN by protocol. See the [R7b archive](results/r7b_rebel_h1_20261204_r1/README.md). These results reject the teacher candidates, not the overall hypothesis. The HotpotQA candidate audit records unresolved overlap risk in the FLAN instruction-tuning mix, so HotpotQA is not treated as a clean confirmation set.
