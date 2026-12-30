# R75 v8 r10 independent review packet

Status: **OPEN; DRAFT; NOT FROZEN; NO DATA GENERATED.** This exact review target supersedes v8 r9 after a data-free registry check found that L020-D surface-order metadata did not match its unchanged wording. The r10 change is metadata-only; the earlier r8→r9 text repair remains unreviewed. All workbooks are blank; an independent reviewer must assess every exact form against this r10 version.

## Exact review target

- Candidate: [`template_registry_candidate_v8_r10.json`](../experiments/faustus_r75/template_registry_candidate_v8_r10.json)
- Candidate SHA-256: `153f6aa87ce5a2bae91d1cd044cf170aa8d6bd5a729ceeb398905814dd3458be`
- Parent: v8 r9, SHA-256 `c81ba0b8303629c50600d3b947d9f9a25e1d4dc8541908e7eb429da9e4b88704`
- Semantic worksheet: [`R75_CANDIDATE_V8_R10_REVIEW_WORKBOOK.csv`](R75_CANDIDATE_V8_R10_REVIEW_WORKBOOK.csv)
- Trigger/tag worksheet: [`R75_CANDIDATE_V8_R10_TRIGGER_TAG_WORKSHEET.csv`](R75_CANDIDATE_V8_R10_TRIGGER_TAG_WORKSHEET.csv)
- Trigger-overlap worksheet: [`R75_CANDIDATE_V8_R10_TRIGGER_OVERLAP_WORKSHEET.csv`](R75_CANDIDATE_V8_R10_TRIGGER_OVERLAP_WORKSHEET.csv)
- Bindings: same source, preregistration, and audit documents as r8; see candidate `source_hashes` and run archive.
- All answer/adjudication cells are blank. There are 28 lineages × 5 labels = 140 forms (train 60, validation 40, confirmation 40); the trigger-overlap worksheet contains 66 exact cross-split items.

## Author-side prescreen correction

The parent r8 form L020-D said: “The taxonomy connects general class `{b}` to its narrower subclass `{a}`.” The registered D direction is narrower subclass `{a}` → broader superclass `{b}`. The phrase “connects B to its narrower subclass A” could be read as a parent-to-child directed link, contrary to the registered edge direction. R9 changes only this form to: “In the taxonomy, narrower class `{a}` is a descendant of general class `{b}`.” This states the intended ordering more directly.

This is an author-side red-flag correction, not an independent entailment, naturalness, or direction judgment. Reviewers must still review L020-D and all other forms from scratch against the r10 hash. R10 does not alter that sentence; it records its visible placeholder order as `{a}` then `{b}`. The sentence remains unreviewed and may still be rejected or judged ambiguous. Never populate a worksheet to satisfy the gate.

## Required review

Use the v8 r9 packet's semantic, trigger/tag, overlap, independence, and return instructions, with the exact r10 target hash. In brief: check each sentence for exactly one intended primitive edge, direction, extra entailed edges and naturalness; identify actual form-specific trigger phrases, voice/construction/negation/modifiers; adjudicate all 66 listed cross-split overlaps in context; disclose reviewer role, date and conflicts. The reviewer must be independent of the authors. Mechanical verification cannot substitute for these judgments.

No row generation, model fitting, or validation/confirmation work is authorized until review returns, identity/conflict is checked, necessary revisions are made, and all existing freeze/environment/generator/audit gates pass.

## Reproduction and evidence

To rebuild the candidate exactly, use a temporary worktree at the builder freeze commit `dfc3a4cf91b27bc0c9ec6846f8a5d2be863b3a1e` (the r10 output path does not yet exist there): `git worktree add --detach /tmp/r75-r10-build dfc3a4cf91b27bc0c9ec6846f8a5d2be863b3a1e`, then run `python scripts/prepare_faustus_r75_v8_r10_review_candidate.py --output experiments/faustus_r75/template_registry_candidate_v8_r10.json`. The builder refuses overwrite, verifies the exact r9 parent and patches only the registered surface-order field. Export the three blank workbooks with `scripts/export_faustus_r75_review_workbook.py`, `scripts/export_faustus_r75_trigger_tag_worksheet.py`, and `scripts/export_faustus_r75_trigger_overlap_worksheet.py` using the candidate above. Within template records, R10 changes only L020-D `surface_argument_order` from `["b","a"]` to `["a","b"]`; outer provenance fields identify r9 as parent and the new builder. It does not settle the still-required review judgments. The [R9 gate archive](../results/r75_v8r9_review_gate_20261226_attempt001/README.md) preserves the failed prior candidate.

Overall objective remains **ACTIVE / NOT COMPLETE**.
