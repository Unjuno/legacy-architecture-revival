# Next H1 cycle: candidate screen

Date: 2026-12-07. Status: **decision screen only; no new corpus, model, or evaluation access**. This note compares already audited candidates to avoid repeating a completed H3 study or advancing a candidate whose data/semantic gates remain closed.

## H / T / D / C / U

- **H:** R75 remains the most actionable FAUSTUS-aligned H1 candidate among the audited options, and no alternative currently removes its critical independent-review gate while improving task fit and readiness.
- **T:** Compare the current repository's source, rights, task-fit, implementation, and gate status for R75, R83, R99, R88, R89, and R27. Read existing audits/results only; inspect no new data payload.
- **D:** Keep R75 first if it has a source-grounded executable semantic target, project-controlled data rights, and a frozen implementation, while documenting every remaining prerequisite. An alternative advances only if it is both better justified and actually clears its rights/task/quality gates.
- **C:** Repository statuses may be stale or omit work completed elsewhere; candidate ranking is judgment, not a statistical result. A human reviewer may prefer a different tradeoff.
- **U:** This is not H1 evidence, a historical-cause finding, or a legal determination. No data, model, or evaluation was opened.

## Candidate comparison

| Candidate | Fit to the next research question | Main gate / limitation | Decision |
|---|---|---|---|
| **R75 FAUSTUS relation structure** | Directly tests text-to-directed-edge acquisition feeding a fixed, source-crosswalked marker path and collision executor. Project-authored CC0 data avoid third-party corpus reuse. Runner, independent graph oracle/verifier, lock, query grammar, and frozen H1 criteria exist. | All 140 exact sentence forms lack independent human judgments for entailment, direction, unintended edges, and naturalness. Until that gate passes, generation/training/scoring is prohibited. Synthetic templated English does not test natural-document competence, and R75 itself has no speed gate. | **Keep as primary.** This is the most mature, closest-to-FAUSTUS H1 path, conditional on independent review. |
| **R83 LogicInference-style project-authored task** | Can target multi-step proof construction and an attention-free symbolic executor. External generator code is Apache-2.0; the follow-on corpus would be independently authored. | No H1/H2/H3 protocol is registered. R3's controlled grammar gave parser A 72/72, so R83 must avoid inherited grammar and prove a non-ceiling baseline. New cues require independent semantic review and an independent oracle before data. | **Fallback design lead**, not a ready replacement. It shares the human-review dependency and has more protocol work than R75. |
| **R99 GeoQuery / CHILL** | Strong historical connection and executable query denotations; relevant to parsing and knowledge acquisition. Correct ACL split metadata have been identified. The official UT page explicitly applies GPL 2.0 to named Prolog files including `geoqueries250` and `geoqueries880`; see [Amendment 001](R99_PROLOG_VARIANT_SCOPE_AMENDMENT_001.md). | The separately hosted WASP FunQL XML remains uncleared. Even for official Prolog data, exact labels/semantics, row identity, source/template leakage, supported query coverage, a usable executor, and historical CHILL source availability remain open. No payload was accessed. | **Advance only official Prolog variant to task-design review.** Keep R75 primary; do not use WASP XML/NQG splits without separate terms clearance. |
| **R88 FrameNet / FrameBench** | Human-labeled frame/role structures are natural text-to-graph targets. | Current FrameNet upstream request site does not state usable terms and shows a TODO Terms page; third-party CC BY metadata conflict. English FrameBench rights are unclear; Japanese FrameBench lacks typed graph/view-repair labels. | **Park.** No payload access. |
| **R89 UP Gold Vietnamese–Tatoeba** | Predicate/argument and role labels could supervise text-to-structure. Several source IDs resolve to current CC BY Tatoeba entries. | Seven of 378 sentence rights remain unresolved; repository issues surfaced possible quality defects and public labels before split freeze; 17 rows/components are quarantined; release identity and annotation-quality process remain unsettled. | **Park before modeling.** Not a ready confirmation study. |
| **R27 ZOGRASCOPE** | Licensed NL-to-Cypher query generation and structured output; AST skeletons can test parsing components. | Pole graph terms are unresolved, so graph execution/application claims are unavailable. The H1 feature/readout and direct MLP H3 candidates already failed on their scoped tasks; this is not a fresh FAUSTUS inference path. | **Do not repeat as next cycle.** Preserve existing scoped failures and task boundary. |

## Decision and next action

R75 remains the primary next H1 cycle because it best matches the FAUSTUS semantic path and is closest to execution readiness. Its independent semantic review is a real, external research prerequisite; the project-author review, code checks, or automated validators cannot substitute for it. The blank workbook is [`R75_CANDIDATE_V8_R7_REVIEW_WORKBOOK.csv`](R75_CANDIDATE_V8_R7_REVIEW_WORKBOOK.csv), and the supplemental trigger/tag worksheet and intake procedure are listed in the [R75 reviewer packet](R75_CANDIDATE_V8_R7_REVIEW_PACKET.md). A separate source audit found that the prior freeze verifier did not bind the returned per-form trigger phrases or cross-split overlap adjudication into the final registry gate. A preregistered static remediation now adds these fail-closed checks and a new amendment hash binding, but its behavior has not been tested and r7 cannot pass it; after independent human review, a new candidate must incorporate the annotations and pass the strengthened verifier ([audit](R75_TRIGGER_METADATA_FREEZE_GATE_AUDIT_20261207.md), [remediation](../results/r75_trigger_freeze_gate_remediation_20261207_r1/README.md)). The official Prolog-only R99 path is now a better documented fallback at the source-terms level, but still requires a task and leakage audit before any payload use.

While review is pending, continue non-invasive source/protocol work. R99 may proceed to task-design and provenance planning only for the official UT Prolog variant; do not use the separately hosted XML without separate clearance. Do not generate R75 data or silently switch to R83: it has its own non-ceiling and independent-review requirements. Once R75 is reviewed, first freeze the validated registry and re-run the existing registry/corpus gates; only then create the preregistered development corpus and use the already pinned CPU model assets. If a reviewer cannot be obtained, record that dependency and make a deliberate new candidate decision rather than calling R75 or the overall program complete.

## Existing records

- [R75 protocol and review packet](R75_FAUSTUS_RELATION_STRUCTURE_TRANSFER.md)
- [R83 candidate audit](R83_LOGICINFERENCE_CANDIDATE_AUDIT.md)
- [R88 source audit](R88_FRAMESEMANTIC_CORPUS_AUDIT.md)
- [R89 candidate audit](R89_UP_GOLD_CANDIDATE_AUDIT.md)
- [R99 GeoQuery/CHILL audit](R99_GEOQUERY_CHILL_CANDIDATE_AUDIT.md)
- [R27 ZOGRASCOPE audit](R27_ZOGRASCOPE_CANDIDATE_AUDIT.md)
