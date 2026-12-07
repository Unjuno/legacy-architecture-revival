# R75 v8 r7 independent semantic review packet

Status: **OPEN / 140 INDEPENDENT HUMAN DECISIONS REQUIRED / NO DATA GENERATED** (2026-12-06).

This packet is for a qualified reviewer independent of the candidate author. R7 corrects the stale source-crosswalk hash binding found in the r6 audit; exact template wording and role metadata are unchanged from r6. Review each exact sentence in the [blank workbook](R75_CANDIDATE_V8_R7_REVIEW_WORKBOOK.csv), one decision per row. Do not infer approval from mechanical checks or model-generated judgments. For each item, assess whether the sentence asserts exactly one directed primitive edge with the declared roles, whether direction is correct, whether an extra edge is entailed, and whether wording is natural and unambiguous. Record `APPROVED` only if the registered truth condition is entailed and the non-entailments are respected; otherwise record `REJECTED` or `REVISE` with a rationale and proposed replacement.

## Candidate identity and scope

- Registry: `experiments/faustus_r75/template_registry_candidate_v8_r7.json`
- Registry SHA-256: `3e9e1ddca1e0c41dbea473c2459bd5e96409d539ebe9f81420d7e041ca78dd50`
- Mechanical audit: `results/r75_template_candidate_v8_20261206_r7/audit.json`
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

Amendment 005 notes that `frame_f` is both an S-edge source and an I-edge source. A later primary-source audit found this combination consistent with Norvig's representation when `frame_f` denotes a specific event/frame instance: the article's `HAVING.1` representation has type `HAVING` and named slot fillers in one internal structure (§7, printed p. 588); Table 2's Filler path uses the corresponding `F^- S^- I D*` composition (printed p. 599). See [source audit](R75_FRAME_INSTANCE_SLOT_MEMBERSHIP_SOURCE_AUDIT.md). This author-side topology clarification does not review or approve the 140 English statements. Reviewers should still reject wording that treats `frame_f` as a class while assigning it instance membership, or otherwise leaves the role ambiguous. The independent 140-row human gate remains open; no benchmark examples or labels have been generated.

## Supplemental per-form metadata worksheet

The blank semantic workbook remains the primary record for entailment, edge direction, extra edges, naturalness, and revisions. An additive [trigger/tag worksheet](../results/r75_v8r7_trigger_tag_worksheet_20261207_r1/README.md) supplies separate blank cells for each form’s primary trigger phrase(s), voice, construction, negation, modifiers, reviewer role, date, and rationale. It is a reviewer aid only; label-level cue inventories and simple surface matches are shown as reference after the answer fields and are not adjudicated values. No review decision is prefilled, and the 140-item independent gate remains open.

## Returned-sheet intake check

After completing both the semantic workbook and supplemental trigger/tag sheet, run [`verify_faustus_r75_review_intake.py`](../scripts/verify_faustus_r75_review_intake.py) against the exact returned CSVs and this frozen registry. It checks row identity, unchanged candidate text/roles/truth-condition/reference fields, required responses, and revision presence for non-approval decisions. A structurally complete result still does not establish semantic correctness or reviewer independence, update the registry, or open the generation gate. Its mechanics-only smoke is [`smoke_faustus_r75_review_intake.py`](../scripts/smoke_faustus_r75_review_intake.py); synthetic fixture entries are not review judgments.

## Review record

Reviewer: ____________________  Affiliation/role: ____________________  Date: __________  Conflict statement: ____________________

Return the completed workbook with reviewer identity/date and row-level rationale. Candidate authors must preserve the original and create an additive adjudicated version; no row may be silently overwritten. Require 140 explicit decisions and independent audit before considering a freeze.
