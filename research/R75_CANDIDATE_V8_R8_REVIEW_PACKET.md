# R75 v8 r8 independent review packet

Status: **OPEN; NOT FROZEN; NO DATA GENERATED.** This review target supersedes v8 r7 because the current registry gate now binds Amendments 007 and 008. v8 r8 retains the exact v8 r7 English forms and role/truth-condition metadata, adds blank trigger-review fields, refreshes source-document hashes, and adds the currently required overlap-adjudication field. The candidate is still blocked until independent review is completed and any necessary changes are adjudicated.

## Exact review target

- Candidate: [`template_registry_candidate_v8_r8.json`](../experiments/faustus_r75/template_registry_candidate_v8_r8.json)
- Candidate SHA-256: `d6725c732762b77d78f6947af44bc0aae6928c069b74d922d2ec2f9f8b3e0bdc`
- Parent v8 r7 SHA-256: `3e9e1ddca1e0c41dbea473c2459bd5e96409d539ebe9f81420d7e041ca78dd50`
- Semantic worksheet: [`R75_CANDIDATE_V8_R8_REVIEW_WORKBOOK.csv`](R75_CANDIDATE_V8_R8_REVIEW_WORKBOOK.csv)
- Trigger/tag worksheet: [`R75_CANDIDATE_V8_R8_TRIGGER_TAG_WORKSHEET.csv`](R75_CANDIDATE_V8_R8_TRIGGER_TAG_WORKSHEET.csv)
- Exact trigger-overlap worksheet: [`R75_CANDIDATE_V8_R8_TRIGGER_OVERLAP_WORKSHEET.csv`](R75_CANDIDATE_V8_R8_TRIGGER_OVERLAP_WORKSHEET.csv), with all 66 phrase/split-pair contexts and blank adjudication fields.
- Current bindings include R75 plan, Amendments 001–005 and 007–008, source crosswalk, and registry audit specification.
- 28 lineages × 5 labels = 140 exact forms (train 60, validation 40, confirmation 40). All reviewer-answer fields in the three worksheets are blank.

Review this exact candidate hash. A response on r7 does not transfer automatically. If any wording, role, condition, trigger, or tag changes, produce an additive candidate and review the affected exact forms again. Never fill answers in a worksheet just to pass the validator.

## Semantic review

Review every row of the semantic worksheet independently. Check whether the exact sentence entails exactly one directed primitive edge with the declared source and target roles; whether the direction is correct; whether it asserts any extra edge; and whether it is natural, unambiguous English. Record `APPROVED`, `REJECTED`, or `REVISE` and explain each rejection/revision. Approval requires all of the registered truth condition and none of the listed non-entailments to be violated. Do not infer naturalness or entailment from word overlap or generated model judgements.

- `I`: individual/instance → class membership.
- `D`: narrower subclass → broader superclass.
- `S`: frame/class → named relation slot.
- `C`: relation slot → admissible filler type (range constraint).
- `F`: relation slot → actual recorded filler object.

Inspect C/F contrasts especially carefully. An admissible type must not become an actual value; an actual value must not become a universal type constraint. Also check reverse direction, class-versus-individual ambiguity, scope, and unintended extra assertions.

Primary source: Norvig (1989), “Marker Passing as a Weak Method for Text Inferencing,” *Cognitive Science* 13(4), 569–620, DOI [10.1207/s15516709cog1304_4](https://doi.org/10.1207/s15516709cog1304_4), Table 1, printed p. 595; source crosswalk is bound into the candidate. The task scope is the registered Table 1 edge meanings only, not the full FAUSTUS system.

## Trigger/tag review and overlap adjudication

For each exact form, inspect the proposed primary triggers in the candidate and record the actual phrase(s) that carry its edge meaning, plus rationale, voice, construction, negation, modifiers, reviewer role/date, and notes in the trigger/tag worksheet. The answer fields are blank. Treat the candidate's `primary_triggers` as unreviewed author metadata, not ground truth. An empty or revised trigger list must be recorded faithfully, not forced to match the initial list.

The validator currently enumerates 66 exact normalized trigger overlaps across labels/splits from the unreviewed inventory. Use the exact-overlap worksheet to inspect the forms on both sides of each phrase/split pair. Adjudicate each intersection in the candidate using `ACCEPT_NECESSARY_CUE` with independent-human role/date/rationale or revise the candidate where reuse creates an uncontrolled shortcut. The reviewer must decide the semantics; the automatically generated list is not an approval. Paraphrase leakage and non-exact semantic shortcuts still need qualitative scrutiny.

## Independence and return record

Reviewer identity, affiliation/role, date, and conflict statement must accompany the completed workbooks. Reviewer must be independent of candidate authorship. Repository-maintainer validation of the declared role/conflict is separate from the verifier's syntax checks. A structural intake PASS alone does not establish semantic correctness or reviewer independence.

Return all three completed CSVs against the candidate hash above: the semantic worksheet, trigger/tag worksheet, and trigger-overlap worksheet. Preserve the original blanks. Candidate authors must make an additive reviewed registry version; no input file or prior review is overwritten. No rows may be generated until semantic, trigger, overlap, registry hash, generator, environment, and downstream gates pass.

## Candidate preparation and fail-closed status

`python scripts/prepare_faustus_r75_v8_r8_review_candidate.py --output experiments/faustus_r75/template_registry_candidate_v8_r8.json` recreates the metadata-current draft from r7, asserts every per-form record remains byte-equivalent after removal of the added blank `trigger_review` field, and refuses overwrite. The three worksheet exporters produce blank answer cells. The current registry verifier returns `FAIL_DO_NOT_GENERATE` by design: there are 140 pending semantic reviews, 140 pending trigger-review records, 66 pending exact-overlap adjudications, and draft status. It reports no stale source-document hashes. No corpus rows or model outputs exist.
