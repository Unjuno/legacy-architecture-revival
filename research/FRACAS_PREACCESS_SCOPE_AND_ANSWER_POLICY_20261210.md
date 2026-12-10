# FraCaS pre-access scope and answer-policy gate (2026-12-10)

Status: **PRE-ACCESS PROTOCOL; `NOT_READY_FOR_PAYLOAD`.** At initial protocol creation no FraCaS item/XML/PDF example had been accessed. Later, an author-side source search incidentally surfaced item-text excerpts without using them for analysis or scoring; see [Amendment 002](FRACAS_PREACCESS_SCOPE_AND_ANSWER_POLICY_AMENDMENT_002_20261210.md). The rights gate remains closed. This document fixes inventory and scoring rules only if rights/provenance are later resolved; it does not register or run H1/H2/H3.

## H / T / D / C / U

- **H (feasibility hypothesis):** A bounded, source-defined subset of FraCaS can be evaluated without changing the target by this project's current single-premise Natural Logic route, once a non-synthetic lexical provider and source-faithful answer adapter are available.
- **T (minimum pre-access task):** Reconcile primary-source descriptions of the suite and existing route code; freeze artifact identity, item-handling policy, abstention/coverage accounting, and preconditions for any later blind inventory pass. Do not request or inspect suite payload.
- **D (decision):** Advance to item inventory only if (1) written rights/provenance review accepts the exact MultiFraCaS extracted-suite artifact, (2) a non-synthetic lexical provider is integrated into the same full route and independently replayable, and (3) source definitions for inference status and each answer form are adjudicated. Current decision: **`NOT_READY_FOR_PAYLOAD`**. At initial registration, code did not satisfy (2). Amendment001 later satisfies (2) narrowly via the local parsed WordNet noun provider; (1) and (3) remain unresolved. Source statements about CC BY 4.0 do not alone settle (1).
- **C (competing explanations):** A low score or low coverage could reflect parser errors, alignment mismatch, missing lexical evidence, unsupported scope, or answer conversion rather than the natural-logic calculus. A high score on a hand-selected fragment could be selection bias or benchmark memorization.
- **U (uncertainty):** No numbered item, suite label, example, XML row, split, or payload hash was inspected. The precise count of valid inference items, answer frequencies, in-scope phenomenon counts, and artifact rights chain remain unknown. This document contains no accuracy or coverage estimate.

## Artifact and rights boundary

Candidate artifact is the author-associated MultiFraCaS extracted-suite PDF, `D16-test-suite-only.pdf`, because the source screen observed its CC BY 4.0 notice. Do not substitute the Stanford XML conversion or a mirror: the original D1.6 report attributes copyright to individual authors, and the converter's public-domain statement does not itself establish authority over all consortium material. Before any PDF payload access, record a human rights/provenance decision for the exact file and permitted extraction/derived-output handling. Preserve attribution and the cited D1.6 source if cleared. If unresolved, remain parked.

## Frozen item inventory policy (only after rights clearance)

1. Freeze the exact artifact URL/version, retrieval date, bytes, SHA-256, license notice, extractor version, and immutable raw copy before opening content.
2. Treat all 346 numbered entries as the **intention-to-evaluate (ITE) denominator**. Never silently remove items because the system cannot parse them, lacks lexical evidence, or returns an inconvenient answer.
3. Two independent human curators, blind to every system output, classify each entry as `INFERENCE_PROBLEM`, `ILLUSTRATIVE_EXAMPLE`, or `SOURCE_UNCLEAR`; record the source-based reason and answer form. A third adjudicator resolves disagreements. No model-generated judgment may fill a review field.
4. Freeze the valid-problem denominator only after adjudication. `ILLUSTRATIVE_EXAMPLE` and `SOURCE_UNCLEAR` remain visible in the ITE ledger and are excluded only from the valid-problem denominator with their separate counts reported. If the suite source does not mark examples clearly, do not infer status from model fit or prediction.
5. Record number of premises, query/hypothesis form, phenomenon section, raw gold answer string, normalized answer class, and whether the answer is conditional/explanatory/other. Preserve raw strings in the access-controlled analysis area; publish only the minimum permitted aggregate and hashes.
6. Report accuracy over adjudicated valid inference problems. Separately report a complete 346-entry ITE accounting table with problem-status, answerability, unsupported/abstention, and unscorable counts; do not assign an accuracy label to entries adjudicated as non-problems, and do not hide unclear entries in either accuracy denominator. Report route coverage over the full ITE and valid-problem denominators.

## Frozen answer and abstention policy

- Do not map conditional, explanatory, or otherwise noncanonical answer strings into `YES`, `NO`, or `UNKNOWN` by convenience. The source-level convention must be established for each form before predictions are viewed. If no source-supported mapping exists, classify the form `UNSCORABLE_SOURCE_POLICY`, retain it in the valid-problem ledger, and do not claim a three-way score for it.
- The route's internal five Natural Logic relations (`=`, `@`, `A`, `#`, `|`) are not gold answer labels. The present `ANSWER_BY_RELATION` dictionary is an explicit project convention, not a recovered FraCaS scoring adapter. It cannot be used for benchmark scoring until independently reviewed against source instructions.
- Any parser failure, unsupported dependency/scope, ambiguous alignment, unsupported edit family, missing lexical relation, unresolved sense conflict, unsupported premise count, or unhandled answer form yields `ABSTAIN_UNSUPPORTED`; score it incorrect in the primary accuracy, and report it separately in the coverage table. Never coerce missing evidence to `#`, `|`, `NO`, or `UNKNOWN`.
- For multi-premise items, do not collapse premises into one string or select a convenient subset. Under the current one-premise executor they are out-of-scope and remain incorrect/unsupported in ITE scoring.
- The current supported route is limited to a single target substitution plus identity edits and narrow parsed monotonicity. Insertion/deletion, multiple non-identity edits, multi-premise reasoning and several scope structures are unsupported. These conditions are code-defined before inventory; item classification after clearance must be applied to every item without changing the executor to fit observed labels.

## H1/H2/H3 separation and continuation gate

- **H1:** A future comparison must hold the exact parser/alignment/composition/answer executor fixed and vary only the registered lexical representation. Static A, contextual/learned B, structuralized C, and direct lightweight E routes need a common directional relation contract and independent lexical gold policy. An inference-task result must not be conflated with lexical-only WHiC performance.
- **H2:** Any teacher-to-runtime transfer study must include the complete online route (tokenization, encoder if any, context alignment, lexical lookup, scope/alignment, composition, answer) and separately report offline feature extraction, training, compilation, update cost, and break-even query volume. Runtime attention must be absent for the lightweight claim.
- **H3:** Compare the classical executor with an adequately trained small neural model on byte-identical premise/query inputs and a common parser/lexical feature boundary. Do not compare a warmed native/static route against a model while omitting acquisition costs.
- FraCaS is a fixed public challenge with no untouched confirmation split. Any use can be at most a preregistered exploratory challenge screen; no claim of fresh generalization or independent confirmation is allowed. Select no phenomenon based on observed outputs. Any later H1/H2/H3 result is task-conditional and cannot establish why historical systems underperformed.

## Current code readiness audit

| Requirement | Current repository evidence | Status |
|---|---|---|
| Parser/scope/alignment/composition mechanics | U1/D1 controls and attempt008's eight-case fail-closed mechanics pass; exact authored cases only | Mechanics only |
| Single substitution route | Requires exactly one SUB at the selected target; all other edits KEEP | Narrowly supported |
| Insert/delete/multiple edits | Typed unsupported/rejection paths exercised in attempt008 | Unsupported; count must remain in denominator |
| Superlative monotonicity handoff | Fine tag now reaches scope; one JJS case returns NONMONOTONE and no answer | Finite branch check only |
| Ordinary `the` and other determiners | Unknown determiner rejects rather than guessing | Unsupported; policy is conservative |
| Multi-premise inference | API accepts one premise string; no combining/search contract | Unsupported |
| Real lexical evidence | Amendment001 connects local WordNet nouns through `ParsedNounOnlyStaticProvider` and independently replays five authored cases | Mechanical integration only; lexical coverage/semantic adequacy unknown |
| FraCaS answer scoring | Internal relation→YES/NO/UNKNOWN table is project convention; conditional/explanatory source strings unresolved | **Not ready to score** |
| Rights / exact payload | CC BY 4.0 notice observed for extracted PDF; original attribution/provenance concerns remain | **Not cleared** |
| Item denominator / label distribution | No payload read | Unknown; no coverage estimate |

Therefore the present experiment cannot advance to the 346-item inventory, even as an exploratory benchmark, until the three conditions in D are met. This is a readiness disposition, not a rejection of Natural Logic or a performance failure.

## Primary-source basis

- FraCaS Consortium (1996), *Using the Framework: A Framework for Computational Semantics*, Deliverable D1.6, Chapter 3. Project audit records the report's 346 numbered entries, nine phenomenon sections, premise/query/answer organization, scope limitations, and individual-author copyright notice. See [source audit](FRACAS_NATURAL_LOGIC_CANDIDATE_AUDIT_20261210.md) and [Amendment001](FRACAS_PREACCESS_SCOPE_AND_ANSWER_POLICY_AMENDMENT_001_20261210.md).
- MacCartney & Manning (2007), “Natural Logic for Textual Inference,” ACL Anthology W07-1431, DOI `10.3115/1654536.1654575`, §§1–3 and Table 1. Describes monotonicity marking, token alignment, atomic relation classification and composition, plus acknowledged scope limitations. This is the mechanism source, not evidence of current implementation equivalence.
- MultiFraCaS extracted-suite PDF notice and Stanford converter provenance are summarized in the source audit; no payload is fetched or used in this plan.

## Reproduction boundary

This plan is an editorial/static audit. Its reproducible repository inputs are the two cited audit documents, `experiments/natlog_h1/run_synthetic_full_path_attempt002.py`, `experiments/natlog_h1/dependency_scope.py`, `experiments/natlog_h1/hypernym_mapping.py`, and `results/natlog_fail_closed_support_boundary_20261210_attempt008/README.md`. No new script or benchmark run is needed to reproduce the readiness decision. Overall goal remains **ACTIVE / NOT COMPLETE**.
