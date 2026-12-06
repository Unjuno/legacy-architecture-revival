# R75 v8 r6 independent semantic review packet

Status: **OPEN / 140 INDEPENDENT HUMAN DECISIONS REQUIRED / NO DATA GENERATED** (2026-12-06).

This packet is for a qualified reviewer independent of the candidate author. Review each exact sentence in the [blank workbook](R75_CANDIDATE_V8_R6_REVIEW_WORKBOOK.csv), one decision per row. Do not infer approval from mechanical checks or model-generated judgments. For each item, assess whether the sentence asserts exactly one directed primitive edge with the declared roles, whether direction is correct, whether an extra edge is entailed, and whether wording is natural and unambiguous. Record `APPROVED` only if the registered truth condition is entailed and the non-entailments are respected; otherwise record `REJECTED` or `REVISE` with a rationale and proposed replacement.

## Candidate identity and scope

- Registry: `experiments/faustus_r75/template_registry_candidate_v8_r6.json`
- SHA-256: see `results/r75_template_candidate_v8_20261206_r6/audit.json`
- 28 lineages × 5 labels = 140 sentence forms.
- All five forms per lineage require review. The candidate binds Amendments 001–005, the current R75 plan, source crosswalk, and audit specification.
- Primary source: Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” DOI `10.1016/0364-0213(89)90024-4`, Table 1, p. 595. This review is limited to the registered Table 1 edge meanings; it does not certify the full FAUSTUS system or natural-language competence.

## Known semantic points requiring attention

- `I`: individual/instance → class membership.
- `D`: narrower subclass → broader superclass, in that direction.
- `S`: frame/class → named relation slot.
- `C`: relation slot → admissible filler type, a universal range constraint.
- `F`: relation slot → actual recorded filler object. An actual filler and an admissible type are distinct roles; no extra class-membership edge may be implied.
- In particular inspect C/F contrast pairs in each lineage; reject wording that collapses possibility/range into an actual value or turns an actual value into a type constraint.
- Review all sentences for unintended reverse direction, existential/universal scope changes, class-vs-individual ambiguity, and extra asserted links.

## Mechanical screen (not semantic evidence)

The data-free validator reports 140/140 normalized-unique strings, zero old cue substring overlaps, zero ≥0.90 cross-lineage similarity triggers, and 142 label-exclusive word types (descriptive only). The gate correctly returns `FAIL_DO_NOT_GENERATE`: all 140 independent human decisions remain pending. These checks do not establish entailment, naturalness, or model performance.

Amendment 005 also records a source-semantic caveat in the proposed graph: `frame_f` is both an S-edge source and an I-edge source. If this role reuse is inconsistent with the intended Table 1 semantics, stop and register a corrected pre-data topology. No benchmark examples or labels have been generated.

## Review record

Reviewer: ____________________  Affiliation/role: ____________________  Date: __________  Conflict statement: ____________________

Return the completed workbook with reviewer identity/date and row-level rationale. Candidate authors must preserve the original and create an additive adjudicated version; no row may be silently overwritten. Require 140 explicit decisions and independent audit before considering a freeze.
