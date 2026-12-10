# R1 implementation specification: Norvig (1989) marker passing

Status: source-extracted specification; partial recognizer/proposer implemented; agenda acceptance remains incomplete. The path grammar below is transcribed from the 1989 primary paper and must not be replaced by the distinct 1987 formulation.

## Source

Peter Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” *Cognitive Science* 13, 569–620. DOI: [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4). Author-hosted full text: <https://www.norvig.com/marker-passing.pdf>.

Table 2 is on printed page 599, Table 3 on printed page 600, and Figure 8 plus section 8.2 on printed page 601 describe the combined nine-state recognizer and marker-state propagation. These page numbers were checked against rendered page images, correcting earlier OCR-derived page estimates. Section 9.1 (printed p. 606) explains why double elaborations wait in the suggestion queue. Section 10 (printed p. 609) describes agenda evaluation of singles before competing alternatives and notes exhaustive combination search is exponential.

## Primitive path-half grammar (Table 2)

The paper uses `I`, `D`, `S`, `C`, `F`, and `V` as primitive link types, `-1` to mean traversal of an inverse link, and `*` for indefinite repetition. A marker path is read from its origin toward the collision.

| Path half | Regular-expression transcription |
|---|---|
| Elaboration | `I D* S C D*` |
| Ref | `I D*` |
| Filler | `F^-1 S^-1 I D*` |
| View | `I D* V D* C^-1` |
| Constraint | `I D* S` |

These patterns specify path shape only. They do not encode semantic plausibility or the content of the concepts.

## Interesting collision pairs (Table 3)

| Inference class | Path half 1 | Path half 2 |
|---|---|---|
| Double Elaboration | Elaboration | Elaboration |
| Elaboration | Elaboration | Ref |
| Reference Resolution | Ref | Ref |
| View Application | Constraint | View |
| Concretion | Elaboration | Filler |
| Relation Concretion | Elaboration | Filler |

The pair match only proposes a class-specific suggestion. In particular, Concretion and Relation Concretion share a pair and must be distinguished by the paper's class-specific criteria/examples; do not collapse them into one generic inference.

## Propagation semantics (section 8.2)

1. Preprocess useful path halves into a finite-state recognizer. The paper's FAUSTUS recognizer has nine states (four bits suffice to encode a state).
2. A newly introduced marker starts at the recognizer's START state and carries its state as it traverses semantic-network links. Figure 8 is a nine-state combined deterministic recognizer, not a set of independent NFAs.
3. At an ACCEPT state at concept `c`, register the marker on `c`'s property list under that accept property.
4. Check only markers registered under properties that pair with this accept property in Table 3; these and only these form useful collision candidates.
5. Continue only along outgoing links represented by the recognizer. Stop a marker when no recognizer transition applies, even if the concept has other outgoing graph links.

6. The paper also describes dynamic antipromiscuity cutoffs (§8.3, printed pp. 601–603): run marker passing on representative texts, rank concepts by accumulated markers, and suppress selected classes of potential inferences at the most heavily marked concepts. This does not stop marker propagation. The current prototype does not implement this cutoff; its effect on candidate volume and recall remains unmeasured.

Implementation should retain marker origin and predecessor/path provenance so the two path halves can be recovered and audited. Duplicate marker states may be merged only where doing so preserves collision bookkeeping and candidate identity; this requires a test against the paper's property-list semantics.

## Agenda behavior to model

- Suggestions may be made, rejected, accepted, or deferred (algorithm steps 3–4, section 2).
- Explicit contradiction can reject a suggestion. Competing suggestions can be deferred when their relative plausibility is unresolved.
- Double elaboration suggestions wait in the queue because a later sentence may supply an explicit slot filler (section 9.1, p. 606).
- Evaluate single suggestions before groups with competing alternatives; evaluate competitors together. The paper avoids exhaustive combinations, which it says would be exponential (section 10, p. 609).
- FAUSTUS is deterministic and does not backtrack after accepting an inference. The paper identifies deeply intertwined alternatives and texts that reverse an apparent inference as limitations.

The agenda's class-specific plausibility, contradiction, and competition criteria must be transcribed from the relevant paper sections before claiming a faithful implementation. A simplified agenda used for a unit test must be labeled as an approximation.

## Minimal implementation acceptance checks

Before introducing learned representations, build hand-authored semantic networks and paths that test:

- each of the five path-half automata accepts valid paths and rejects one-link deviations;
- all six pairings propose exactly the registered class(es), including both classes sharing Elaboration+Filler;
- irrelevant collisions do not produce suggestions;
- marker termination occurs at dead automaton transitions despite unrelated graph edges;
- provenance reconstructs each path half;
- double elaboration is deferred, a later explicit filler can prevent an invented instance, and competing suggestions are evaluated as a group;
- deterministic no-backtracking behavior is explicit and tested.

Use the paper's printed examples and record page/section references for every fixture. These implementation tests establish correspondence to specified mechanics only; they do not establish historical performance, H1, H2, or H3.

## Class-specific suggestion/evaluation criteria (sections 9.1–9.4)

These notes summarize the procedures and examples in the primary text; they are not a claim that every heuristic or underlying KODIAK predicate has been fully reconstructed.

### Elaboration and Double Elaboration (section 9.1, pp. 604–606)

- An Elaboration+Ref collision proposes that the concept at the Ref origin fills the slot identified by the Elaboration path. The paper's accepted example has no contradictory evidence and no better alternative filler (pp. 604–605).
- Reject a proposed filler when the relation's constraints do not match. The paper's example rejects a proposed result because the required temporal `after` relation is violated: the state precedes the event (p. 605).
- Elaboration+Elaboration proposes a mediating instance (Double Elaboration). Hold it on the suggestion queue to allow a later sentence to supply an explicit filler, which would make inventing an instance incorrect (p. 606).
- The full decision logic depends on relation-specific constraints, alternatives, and semantic-network knowledge; a generic graph collision alone cannot decide acceptance.

### Reference Resolution (section 9.2, pp. 606–608)

- Origins marked indefinite are referents; definite origins and pronouns are references; unmarked origins use `Ref` paths (p. 606).
- Ref/reference-to-referent collision proposes the reference-to-referent link. Ref+Ref makes the proposal both ways. Store candidates under each reference (p. 607).
- A single candidate is accepted and an `equate` link is added. With multiple candidates, rank first by number of matching features/relations; break ties by recency and focus (p. 607).
- The paper explicitly calls its evidence combination a primitive counting procedure; it can fail to decide and can make intuitively incorrect decisions. The then-current parser does not compute syntactic constraints such as reflexives/C-command, though the framework could use them if supplied (pp. 607–608).

### View Application (section 9.3, pp. 608–609)

- Do not ordinarily pass markers along View links. A detected constraint violation enables the involved markers to traverse View links (p. 608).
- At Constraint+View collision, propose applying the candidate view only if it can rectify the initiating violation (p. 608).
- If multiple views apply, discard dominated/general views and retain the most specific. If that does not decide, defer for one time unit and retry after possible new links are inferred (p. 609).
- The paper explicitly says preferred metaphorical readings without a constraint violation are not handled (p. 609).

### Concretion and Relation Concretion (section 9.4, pp. 609–610)

- **Concretion** makes a concept interpretation more concrete than strictly entailed by the current representation, adding a `dominate` or `instance` link to a category. Example: `cut the grass` may be concreted to lawn-cutting, enabling associated knowledge such as likely lawnmower use (pp. 609–610).
- **Relation Concretion** specializes a vague relation. In the `with` examples, candidate roles include accompanier, instrument, manner, and a default “along with/in proximity” modifier; relation-specific type constraints eliminate candidates (pp. 610–611 in the source text; verify printed page break against the scan before publication quotation).
- When multiple candidates remain, the evaluation rules favor the more specific interpretation. In `John ate spaghetti with Frank`, accompanier wins over instrument because the semantic candidate at person is more specific; with a fork leaves instrument; gusto allows manner; pesto attached to spaghetti rules out roles requiring an action and permits the default/sauce relation (pp. 610–611).
- The parser's incorrect attachment in the pesto sentence is explicitly discussed as an integration limitation; FAUSTUS does not solve the attachment problem because it is not integrated with the parser (p. 611).

## Source transcription caveats

The paper's printed page 610 continues onto the next printed page in the source scan. Confirm the exact page break around examples (13a–d) before quoting any Relation Concretion detail verbatim. Table 2/3 structure and section 8.2 were separately extracted from the primary PDF. This source extraction does not provide a complete executable definition of all KODIAK type, constraint, specificity, recency, and focus procedures. A minimal implementation must expose these as explicit supplied predicates/heuristics and must be labeled partial until every required rule is transcribed and audited.

## Primary-source architecture claim audit (verified 2026-12-03)

Re-downloaded Norvig's author-hosted PDF and checked the rendered/text-extracted article: DOI [10.1016/0364-0213(89)90024-4](https://doi.org/10.1016/0364-0213(89)90024-4); SHA-256 of the downloaded PDF: `b764cbe6deaf82120c6e19acc61640bf9c9968850166e03976f6fd1c51fb9686`. The article frames marker-state propagation as bounded and potentially efficient in parallel/serial execution (§1, printed pp. 571–572); these are design motivations, not matched modern measurements. Section 8.2 (p. 601) specifies that at an ACCEPT state the marker is registered under a property and only markers under properties that form valid path pairs are checked. Section 8.3 (pp. 601–603) adds dynamic antipromiscuity as a separate control on which inference classes are proposed at high-marker concepts.

Most consequentially for this revival goal, the conclusion (§12, printed pp. 617–618) says marker passing was not crucial to FAUSTUS: NEXUS used breadth-first search to find similar connections, and any search method could substitute if it found equivalent inference types. Norvig characterizes FAUSTUS as testing a shared representation and common inference algorithm; the representation language and inference classes were fixed early, and much of the work went into domain representations (§12, p. 617). This is useful historical evidence that representation design mattered to the project, but it is not controlled proof that representation acquisition was the sole or primary cause of earlier systems' performance limits. It also means this project must compare the recognizer/proposer against strong graph-search alternatives and not assume marker propagation itself has a distinctive advantage.

The source-derived implementation now groups accepted markers by path property before applying Table 3 pairings. A fixture has five path-property groups, where the naive all-pairs count is 10 and the Table-3-compatible count is 3; only the four class suggestions from those three compatible pairs are emitted (Concretion and Relation Concretion share one pair). This fixes the earlier proposer implementation, which enumerated every pair and filtered afterward. It remains a partial recognizer/proposer: no property-list storage model, dynamic antipromiscuity cutoff, KODIAK semantics, or natural-language input is reproduced.

The detailed source-based gap analysis and next eligibility-gate fixture plan for §8.3 antipromiscuity is in [R1_ANTIPROMISCUITY_SOURCE_AUDIT.md](R1_ANTIPROMISCUITY_SOURCE_AUDIT.md). The already-run fixed-K intervention is explicitly not a reproduction of that dynamic, class-specific rule.

The separately registered source-explicit eligibility mechanics are now implemented in `experiments/faustus_minimal/antipromiscuity.py`. `python scripts/verify_faustus_antipromiscuity.py` passes its hand-authored §8.3 cases while preserving accepted path records. Promiscuity and reference-role inputs are external; unenumerated class rules remain `UNSPECIFIED`. This does not implement dynamic top-m selection or demonstrate any semantic or runtime benefit; see [R1_ANTIPROMISCUITY_GATE_PLAN.md](R1_ANTIPROMISCUITY_GATE_PLAN.md).

The same module includes a deterministic top-m selector over supplied marker counts; its mechanics passed, but no representative corpus, count accumulation procedure, or value of m has been selected. Follow-up review of Norvig §§8.3 and 9.1–9.4 did not provide enough explicit evidence to assign promiscuity outcomes to every other class, so those candidates remain `UNSPECIFIED` rather than inheriting inferred rules. See [R1_TOP_M_SELECTION_PLAN.md](R1_TOP_M_SELECTION_PLAN.md) and the source audit for the remaining preregistration requirements.


## Current implementation status (2026-12-03)

A partial implementation is in `experiments/faustus_minimal/marker_states.py`. After rendering the author-hosted PDF page image, the implementation was upgraded to the nine-state DFA in Figure 8 (printed p. 601). The transitions are: `0 --I--> 1`, `0 --F^-1--> 6`; `1 --D--> 1`, `1 --S--> 2`, `1 --V--> 4`; `2 --C--> 3`; `3 --D--> 3`; `4 --D--> 4`, `4 --C^-1--> 5`; `6 --S^-1--> 7`; `7 --I--> 8`; `8 --D--> 8`. Accept properties: state 1 Ref, 2 Constraint, 3 Elaboration, 5 View, 8 Filler. This is transcribed from the rendered figure, not the failed OCR extraction.

`python scripts/verify_faustus_minimal.py` checks the exact nine-state transition map, 15 concrete path tests (each path half with 0/1/2 `D*` repetitions), bounded exhaustive agreement against independently encoded Table 2 pattern matchers for all words of length 0–7 over eight directed link labels, five unique Table 3 pair fixtures in both marker orders, an irrelevant-link dead-end, and reconvergent marker bookkeeping. The bounded enumeration is not a proof for unbounded strings and does not independently verify the paper transcription. It still does not implement full KODIAK marker property-list semantics or class-specific agenda acceptance. It is a Figure-8 path recognizer and collision proposer, not a complete FAUSTUS recreation.


## Agenda prototype status

A parameterized partial agenda is implemented in `experiments/faustus_minimal/agenda.py`. Its focused fixtures (`python scripts/verify_faustus_agenda.py`) exercise delayed Double Elaboration, explicit-filler rejection and competition handling, Reference Resolution rank/tie handling, View violation-repair filtering and specificity/tie deferral, conservative deferral of unresolved Concretion/Relation Concretion competition, and contradiction rejection. Predicates and ranking inputs are caller supplied. A code-to-source audit found that the earlier prototype applied a generic specificity winner to Elaboration and Concretion classes; that rule was removed because the paper describes class-specific constraints/examples, not one general comparator. View ranking now requires an explicit caller-provided `rectifies_violation` flag, matching the precondition stated in §9.3. These remain unverified semantic inputs; the change narrows overclaiming but does not recover KODIAK. This is an operational test harness for transcribed rules, not a recovered KODIAK evaluator or complete FAUSTUS agenda.


An integration fixture in `scripts/verify_faustus_pipeline.py` now exercises the full partial path from hand-authored graph edges through DFA accepts, Table 3 candidate generation, and agenda outcomes for Elaboration and Double Elaboration. It verifies component wiring, not text understanding or semantic correctness.

`scripts/verify_faustus_agenda_wiring.py` adds a focused source-registered contract check: same-origin accepted records do not collide; Table 3 candidates retain marker/path provenance; caller-keyed competitors reach the agenda together; and single suggestions are returned before competitor groups. Typed caller keys separate references and relation slots, reflecting the organization described in Norvig §§9.1–9.2, pp. 604–607; their literal encoding is local. Section 10, p. 612 describes queueing and singles-first ordering. These fixtures do not establish how KODIAK derives identities or correct candidate selection. See [R1_AGENDA_WIRING_PLAN.md](R1_AGENDA_WIRING_PLAN.md).

An optional `evaluate_agenda_with_state` adapter and [`R1_AGENDA_STATE_UPDATE_PLAN.md`](R1_AGENDA_STATE_UPDATE_PLAN.md) check that caller-defined facts from singleton results can become visible to competition resolvers. The adapter receives resolver snapshots by deep copy; the caller controls fact assertion. [`R1_AGENDA_STATE_PARITY_PLAN.md`](R1_AGENDA_STATE_PARITY_PLAN.md) verifies row/callback order and parity with the pure partial agenda when callbacks mirror its declared choices. This verifies interface plumbing, not KODIAK state-update semantics or semantic parity.

Norvig's three-stage suggestion filter (§10, p. 612; §11, pp. 613–614) is represented only by an optional caller-input interface in `experiments/faustus_minimal/candidate_filter.py`: explicit impossibilities are excluded before agenda input; possible and unknown candidates continue to stricter caller-supplied agenda checks. This is not a recovered KODIAK hierarchy/disjointness or contradiction evaluator. Mechanics and limits are registered in [R1_CANDIDATE_FILTER_PLAN.md](R1_CANDIDATE_FILTER_PLAN.md).

The accepted-fact store in `experiments/faustus_minimal/fact_store.py` uses caller-supplied stable IDs and an independent contradiction callback. Its idempotent insert mechanics are fixture-checked against the source's redundant double-elaboration example (§3, printed pp. 576–577) and the separate agenda contradiction filter (§11, p. 613), but the store is not a semantic network or KODIAK truth-maintenance system. See [R1_ACCEPTED_FACT_STORE_PLAN.md](R1_ACCEPTED_FACT_STORE_PLAN.md).

The separate `double_elaboration_is_redundant` predicate checks the source's explicit condition that both component inferences are already adopted (running story, pp. 576–577). It only operates on caller-provided IDs and intentionally does not alter agenda decisions; fixture details are in [R1_DOUBLE_ELABORATION_REDUNDANCY_PLAN.md](R1_DOUBLE_ELABORATION_REDUNDANCY_PLAN.md).

The per-piece loop has a mechanics adapter in `experiments/faustus_minimal/segment_runner.py`: it passes an immutable accepted-fact snapshot to a caller graph builder, then runs marker propagation for that segment only. [`R1_SEGMENT_LOOP_PLAN.md`](R1_SEGMENT_LOOP_PLAN.md) verifies that caller-accepted facts can alter a later synthetic graph while rejected facts do not. This does not implement KODIAK fact-to-link compilation, persistent marker semantics, or end-of-text agenda processing.

Step 6's end-of-text re-evaluation has a generic queue controller, `drain_end_of_text`, in `agenda.py`. Its callback mechanics permit follow-up suggestions and accepted state across rounds. `NO_PROGRESS` and `MAX_ROUNDS` are explicit safety stops chosen by this project, not source-described rules; see [R1_END_OF_TEXT_AGENDA_PLAN.md](R1_END_OF_TEXT_AGENDA_PLAN.md). It is not a faithful KODIAK terminal agenda.

The controller requeues all `DEFERRED` rows by stable ID even when callbacks omit them from generated suggestions. This closes a review-found path that could otherwise silently drop pending work; repeated unchanged deferred IDs are returned as `NO_PROGRESS`.

Refreshed rows with an existing ID take precedence over stale deferred input. No-progress comparison checks full row content, so a changed candidate is retried while an identical one is retained and reported as stalled. These are local controller semantics, not source-specified KODIAK retry rules.

`partition_segment_suggestions` exposes the Double Elaboration wait boundary as caller-indexed queue mechanics: current-segment candidates remain held at an ordinary boundary; older candidates and all terminal candidates release. The focused protocol is [R1_SEGMENT_AGENDA_BOUNDARY_PLAN.md](R1_SEGMENT_AGENDA_BOUNDARY_PLAN.md). The index mapping and actual agenda integration are still external.

The `evaluate_segment_agenda` adapter now wires this partition to `evaluate_agenda_with_state`, refreshing pending rows by stable ID and preserving full rows for deferred outcomes. Terminal deferred rows are returned for the separate Step 6 drain rather than dropped. Parser-derived segment indices, stable-ID construction, and terminal resolver policies remain caller-owned.
