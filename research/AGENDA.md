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
| SHRUTI | Acquisition of relational concepts and rules | Local signal propagation and temporal binding | Hardware parallelism, binding and circuit size |
| HDC/VSA | Feature encoding | Binary or vector algebra and similarity | Projection cost, dimension, interference |
| HRR | Learning structured representations | Circular convolution and correlation | Capacity, noise and numerical stability |
| Weighted finite automata (WFA) | Finding useful finite states | Weighted transitions | State explosion and long dependencies |

Candidates are not yet verified examples of historical failure caused exclusively by representation acquisition. Check the original papers, including alternative explanations and resource assumptions.

## Primary-source starting points

- Norvig (1989), *Marker Passing as a Weak Method for Text Inferencing*. https://doi.org/10.1016/0364-0213(89)90024-4
- Shastri and Ajjanagadde (1993), *From simple associations to systematic reasoning*. https://doi.org/10.1017/S0140525X00030910
- Plate (1995), *Holographic Reduced Representations*. https://doi.org/10.1109/72.377968
- Kanerva (2009), *Hyperdimensional Computing*. https://doi.org/10.1007/s12559-009-9009-8
- West et al. (2022), *Symbolic Knowledge Distillation: from General Language Models to Commonsense Models*. https://aclanthology.org/2022.naacl-main.341/

This bibliography is a starting point, not a completed literature review. Record the source, page or section and interpretation for each specific historical claim.

## Roadmap

| ID | Study | Status |
|---|---|---|
| R0 | HDC digits pilot; audit, reproduce, match inference backends | Pilot archived; confirmation pending |
| R1 | Marker passing and learned knowledge extraction | Synthetic H1 V2 screen PASS under independently committed protocol; real-data/learned-extractor study NOT_RUN; CLUTRR reviewed as a task-design reference but not adopted because redistribution terms are non-commercial and linked template provenance remains unresolved |
| R2 | WFA and state representation extraction | Planned |
| R3 | HDC/HRR for associative memory, binding and incremental knowledge | Planned |
| R4 | Cross-method comparison, scaling, OOD and resource measurements | Planned |

R1 is the next priority because the digits pilot did not establish a distinctive benefit of HDC over a distilled MLP. The draft protocol is in [R1_MARKER_PASSING_PLAN.md](R1_MARKER_PASSING_PLAN.md); the source-extracted implementation specification is [R1_FAUSTUS_IMPLEMENTATION_SPEC.md](R1_FAUSTUS_IMPLEMENTATION_SPEC.md). Start with a small controlled corpus and explicitly separate extraction quality from inference quality. Use an oracle graph as a diagnostic upper bound, a hand-designed extractor as the classical baseline, a learned offline extractor as the representation intervention, and a non-attention query encoder as the deployment candidate. Include strong direct QA/retrieval baselines and an attention teacher. Measure edge correctness, answer accuracy, multi-hop composition, ambiguous/negated relations, graph bytes, extraction cost and end-to-end query cost. Prevent test-question or answer leakage into graph construction. A simple BFS-based approximation is not a faithful FAUSTUS reproduction. The archived synthetic diagnostics are mechanics checks only; none establishes H1/H2/H3. A partial Table 2/3 path recognizer/proposer is now implemented and fixture-checked; it is not a full FAUSTUS reproduction. Next: verify inspect/transcribe Figure 8’s nine-state machine and audit reconvergent-path provenance; a caller-parameterized partial agenda now models several source-described choices, but KODIAK semantics remain absent. Next: audit agenda rules against the paper’s examples and complete collision/property-list semantics before designing any representation-learning comparison. Synthetic results must be labeled and confirmed separately on real data.

The §8.3 source audit is recorded in [R1_ANTIPROMISCUITY_SOURCE_AUDIT.md](R1_ANTIPROMISCUITY_SOURCE_AUDIT.md). Source-explicit eligibility gating passed hand-authored mechanics fixtures; fixed-K sensitivity results remain distinct from the paper's dynamic, class-specific cutoff. A deterministic top-m selector has been added and its mechanics are registered in [R1_TOP_M_SELECTION_PLAN.md](R1_TOP_M_SELECTION_PLAN.md). Next research step: define and preregister a representative, leakage-safe sample and an externally justified m-selection protocol before any corpus-backed cutoff/recall study; continue auditing inference-class-specific §8.3 rules before treating the gate as complete.

CLUTRR's official paper, task splits, and rights are audited in [R1_DATASET_CANDIDATE_AUDIT.md](R1_DATASET_CANDIDATE_AUDIT.md). It informs relation-pattern and template holdout design, but is not adopted or downloaded: the official repository declares CC BY-NC 4.0 and external template/data provenance was not established. The synthetic task plan [R1_SYNTHETIC_RELATION_TASK_PLAN.md](R1_SYNTHETIC_RELATION_TASK_PLAN.md) was revised to v2 after primary-source review found CLUTRR's kinship rules do not map directly onto Norvig's KODIAK link labels; the plan is NOT_RUN and does not count as real-data confirmation or test H2/H3. Next: freeze a Table-2 path/Table-3 collision fixture protocol, then implement only after its split and gold-label checks are specified; continue seeking a redistribution-compatible real corpus for R1 confirmation.

The marker-proposer-to-agenda contract is checked in [R1_AGENDA_WIRING_PLAN.md](R1_AGENDA_WIRING_PLAN.md): provenance is retained, caller-keyed alternatives group by reference or relation slot, distinct keys remain separate, and singles are processed first. Automatic identity/key construction remains unresolved; no semantic conclusion follows from the mechanics fixture.

The singles-first state visibility adapter is recorded in [R1_AGENDA_STATE_UPDATE_PLAN.md](R1_AGENDA_STATE_UPDATE_PLAN.md). It lets caller-defined accepted facts reach later competition resolvers; actual KODIAK assertion and consistency semantics remain unimplemented.

Its ordering/parity mechanics are in [R1_AGENDA_STATE_PARITY_PLAN.md](R1_AGENDA_STATE_PARITY_PLAN.md); held Double Elaboration decisions are reported after ready resolvers and do not update caller state.

The proposal possibility filter contract is in [R1_CANDIDATE_FILTER_PLAN.md](R1_CANDIDATE_FILTER_PLAN.md). It separates caller-proven impossibility from later agenda checks and leaves unknown candidates explicit; no semantic filter is implemented.

Caller-ID fact-store insertion and contradiction callback mechanics are recorded in [R1_ACCEPTED_FACT_STORE_PLAN.md](R1_ACCEPTED_FACT_STORE_PLAN.md); identity, duplicate equivalence, and contradiction semantics still need a target knowledge representation.

The two-component Double Elaboration redundancy condition is tested over supplied IDs in [R1_DOUBLE_ELABORATION_REDUNDANCY_PLAN.md](R1_DOUBLE_ELABORATION_REDUNDANCY_PLAN.md); automatic semantic identity and agenda rejection remain unresolved.

The per-segment propagation loop's caller graph-builder contract is recorded in [R1_SEGMENT_LOOP_PLAN.md](R1_SEGMENT_LOOP_PLAN.md). Accepted facts are visible to later graph construction in a synthetic fixture; primitive-link compilation and marker persistence semantics remain open.

The generic end-of-text agenda drain for source Step 6 is registered in [R1_END_OF_TEXT_AGENDA_PLAN.md](R1_END_OF_TEXT_AGENDA_PLAN.md). It retains unresolved work and uses explicit project safety stops; terminal semantic policy remains unimplemented.

Double Elaboration sentence-boundary scheduling is separately recorded in [R1_SEGMENT_AGENDA_BOUNDARY_PLAN.md](R1_SEGMENT_AGENDA_BOUNDARY_PLAN.md): current-segment suggestions wait, prior-segment suggestions release, and terminal processing releases all pending rows. Segment indexing is caller supplied.

`evaluate_segment_agenda` connects the partition to the state-aware agenda and retains full deferred rows; terminal leftovers are available for caller-controlled Step 6 draining.

No mandatory agent platform. Reward learning and neuromodulation are outside the research scope.
