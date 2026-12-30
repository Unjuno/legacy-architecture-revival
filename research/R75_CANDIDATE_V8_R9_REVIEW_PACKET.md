# R75 v8 r9 independent review packet

Status: **OPEN; DRAFT; NOT FROZEN; NO DATA GENERATED.** This exact review target supersedes v8 r8 after an author-side prescreen identified one possible direction ambiguity in L020-D. The proposed wording repair is not a semantic approval; all review worksheets are blank and an independent reviewer must assess every exact form against this version.

## Exact review target

- Candidate: [`template_registry_candidate_v8_r9.json`](../experiments/faustus_r75/template_registry_candidate_v8_r9.json)
- Candidate SHA-256: `c81ba0b8303629c50600d3b947d9f9a25e1d4dc8541908e7eb429da9e4b88704`
- Parent: v8 r8, SHA-256 `d6725c732762b77d78f6947af44bc0aae6928c069b74d922d2ec2f9f8b3e0bdc`
- Semantic worksheet: [`R75_CANDIDATE_V8_R9_REVIEW_WORKBOOK.csv`](R75_CANDIDATE_V8_R9_REVIEW_WORKBOOK.csv)
- Trigger/tag worksheet: [`R75_CANDIDATE_V8_R9_TRIGGER_TAG_WORKSHEET.csv`](R75_CANDIDATE_V8_R9_TRIGGER_TAG_WORKSHEET.csv)
- Trigger-overlap worksheet: [`R75_CANDIDATE_V8_R9_TRIGGER_OVERLAP_WORKSHEET.csv`](R75_CANDIDATE_V8_R9_TRIGGER_OVERLAP_WORKSHEET.csv)
- Bindings: same source, preregistration, and audit documents as r8; see candidate `source_hashes` and run archive.
- All answer/adjudication cells are blank. There are 28 lineages × 5 labels = 140 forms (train 60, validation 40, confirmation 40); the trigger-overlap worksheet contains 66 exact cross-split items.

## Author-side prescreen correction

The parent r8 form L020-D said: “The taxonomy connects general class `{b}` to its narrower subclass `{a}`.” The registered D direction is narrower subclass `{a}` → broader superclass `{b}`. The phrase “connects B to its narrower subclass A” could be read as a parent-to-child directed link, contrary to the registered edge direction. R9 changes only this form to: “In the taxonomy, narrower class `{a}` is a descendant of general class `{b}`.” This states the intended ordering more directly.

This is an author-side red-flag correction, not an independent entailment, naturalness, or direction judgment. Reviewers must still review L020-D and all other forms from scratch against the r9 hash. If the replacement is rejected or remains ambiguous, revise additively again; never populate a worksheet to satisfy the gate.

## Required review

Use the v8 r8 packet's full semantic, trigger/tag, overlap, independence, and return instructions, updating the target hash to r9. In brief: check each sentence for exactly one intended primitive edge, direction, extra entailed edges and naturalness; identify actual form-specific trigger phrases, voice/construction/negation/modifiers; adjudicate all 66 listed cross-split overlaps in context; disclose reviewer role, date and conflicts. The reviewer must be independent of the authors. Mechanical verification cannot substitute for these judgments.

No row generation, model fitting, or validation/confirmation work is authorized until review returns, identity/conflict is checked, necessary revisions are made, and all existing freeze/environment/generator/audit gates pass.

## Reproduction and evidence

Run `python scripts/prepare_faustus_r75_v8_r9_review_candidate.py --output experiments/faustus_r75/template_registry_candidate_v8_r9.json` in a clean tree where that output does not exist; it refuses overwrite and verifies the exact parent phrase. Export the three blank workbooks with `scripts/export_faustus_r75_review_workbook.py`, `scripts/export_faustus_r75_trigger_tag_worksheet.py`, and `scripts/export_faustus_r75_trigger_overlap_worksheet.py` using the candidate above. The [author prescreen archive](../results/r75_v8r9_author_prescreen_20261210_attempt001/README.md) records hashes and the expected fail-closed validator state.

Overall objective remains **ACTIVE / NOT COMPLETE**.
