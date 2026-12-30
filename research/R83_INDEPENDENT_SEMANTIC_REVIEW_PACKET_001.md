# R83 independent semantic and protocol review packet 001

Date: 2026-12-08  
Status: **PREPARED FOR INDEPENDENT REVIEW; NOT REVIEWED; NOT REGISTERED; NO DATA GENERATED.**  
Scope: exact cue manifest and pre-data H1 implementation only. This packet does not claim a completed review or authorize generation.

## Why R83 is being reviewed

R83 is a project-authored controlled-English task in which text describes unary material implications; a fixed reachability executor answers multi-step queries. The planned contrast is a compositional symbolic parser (A) against a frozen pretrained encoder plus typed edge readout (B), with gold-graph oracle O. The construct is H1 (representation quality into a fixed classical executor) only. B uses an encoder at inference, so R83 cannot by itself establish lightweight deployment, H2, H3, ordinary-language competence, or why historical systems underperformed.

R75 remains the closest FAUSTUS-specific path, but its r8 package still needs 140 sentence judgments, 140 trigger/tag reviews, and 66 overlap adjudications. R83 is a scoped alternative for multi-step implication reasoning, not a substitute for R75 or a claim of full FAUSTUS. Other screened routes are not ready: R99's official Prolog retrieval failed at the official endpoint, and ExplaGraphs does not specify an executable symbolic inference calculus for its graphs.

## Exact files to review

The source set is enumerated in [`R83_REVIEW_PACKET_001_SOURCE_SHA256SUMS`](R83_REVIEW_PACKET_001_SOURCE_SHA256SUMS). Each digest binds an exact file; any changed source requires a new additive packet. The current source set includes the draft protocol and Amendments 001–003, the 17-row cue manifest, relation/controlled-language implementation, generator, closure oracle, marker executor, symbolic baseline, scorer, fit-only trainer, independent generated-data verifier, schema, model manifest and dependency lock. The reviewed packet itself is not a registration record.

The row-level answer form is [`R83_CUE_SEMANTIC_REVIEW_WORKSHEET_001.csv`](R83_CUE_SEMANTIC_REVIEW_WORKSHEET_001.csv). All reviewer answer fields are blank. The expected label is copied from author metadata and is not ground truth.

## Required independent checks

1. **Per-cue meaning.** For each exact sentence template, assess whether an ordinary competent reader in the stipulated propositional fragment would infer exactly the directed material implication `x → y`, its reverse, no implication, or an ambiguous/extra assertion. For `NO_EDGE`, assess whether “alongside” asserts implication under the task context. Explain every `REJECT`, `REVISE`, or `UNCERTAIN` result. Do not infer direction from placeholder order alone.
2. **Scope and naturalness.** Flag causal, temporal, epistemic, modal, or domain readings that differ from material implication; flag unnatural wording and any dependence on unstated conventions. In particular inspect the four development and four confirmation forms for equivalence under the registered fragment, and distinguish truth-functional validity from ordinary “interpretation” readings.
3. **Parser/source audit.** Confirm that A covers all eight fit forms and returns `UNPARSED` on every held-out form; confirm the candidate-pair ordering and cue orientation agree across parser, generator, and evaluator. Check that no held-out cue is silently treated as `NO_EDGE`.
4. **Oracle and task audit.** Inspect whether the separately implemented least-fixed-point oracle and marker executor answer the specified reachability queries; whether split/group constraints and held-out-dependent positive query requirements actually test composition; and whether the scorer enforces the registered development/confirmation gates without accessing confirmation early.
5. **Construct boundary.** Confirm that a positive result would support only H1 on generated controlled English, with B's transformer charged in the serving path. Do not infer H2/H3, full FAUSTUS, open-domain performance, or historical causation.

## Response and independence

Complete one row per cue in the worksheet. Also provide name or verifiable identity, affiliation/role, date, relevant expertise, confirmation that the reviewer did not author or implement the candidate, conflict statement, and whether the review was performed from the exact bound files. A repository maintainer must separately validate identity, role, independence, and conflicts; worksheet syntax checks cannot do so.

Reviewer should record `APPROVE`, `REJECT`, `REVISE`, or `UNCERTAIN` for each cue and include a short explanation. Do not edit the source files or fill the worksheet merely to pass a verifier. Any substantive revision must be a new cue manifest/protocol version, with affected cues reviewed again. Preserve returned files unchanged and add an intake record; do not overwrite this blank worksheet.

## Gate status and next action

Current status is **review required**. Existing internal checks and fixtures are only mechanics evidence; the internal review report explicitly says cue semantics and scorer/adjudicator remain unreviewed by an independent person. No generation, fitting, benchmark scoring, or confirmation access is authorized until independent review, maintainer identity/conflict validation, final hash freeze, registration, and all existing guards pass.

Next action: obtain the review from an independent human. If no reviewer is available, keep R83 `NOT_REGISTERED` and continue source/code work without generating corpus rows. R75 retains priority if its exact-hash human review arrives first.
