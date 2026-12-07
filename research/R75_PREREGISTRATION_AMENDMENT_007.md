# R75 preregistration amendment 007 — trigger metadata freeze gate

Date: 2026-12-07. This amendment operationalizes the already registered requirements for primary trigger phrases per exact template and cross-split trigger-overlap review. It adds no corpus rows, changes no wording, and changes no H1 threshold, sample size, hypothesis, model, or split.

## H / T / D / C / U

- **H:** Binding human-reviewed trigger annotations and explicit cross-split overlap dispositions into the frozen registry will prevent an unreviewed label-level trigger inventory from passing the R75 freeze gate.
- **T:** For every exact form, store `primary_triggers` as the reviewed phrase list and add `trigger_review` with an equal `phrases` list, reviewer role, date, and rationale. Add one top-level `trigger_overlap_adjudications` entry for each exact normalized phrase shared across splits within a label. Run the fail-closed registry verifier before any data generation.
- **D:** A registry passes this amendment only if all exact forms have matching trigger annotations attributed to an independent human; the verifier enumerates all exact cross-split phrase intersections; and every intersection has exactly one `ACCEPT_NECESSARY_CUE` adjudication with independent-human reviewer role, date, and rationale. Missing, mismatched, duplicate, extra, or `REVISE_CANDIDATE` records fail the freeze gate. The verifier report must expose the intersections and adjudication status.
- **C:** Human phrase annotations and overlap dispositions can still be mistaken or dishonest. Exact phrase overlap does not detect all paraphrase, lexical relatedness, or semantic shortcuts. The existing surface and semantic reviews remain necessary.
- **U:** No independent review has been returned. The r7 registry remains a historical draft and does not acquire approval from this amendment. A new additive registry version is required after review; no task-data generation is authorized by this change.

## Frozen registry fields

Each template record's `primary_triggers` is a nonempty list of exact primary phrase strings. `trigger_review` must contain:

```json
{
  "phrases": ["phrase copied from primary_triggers"],
  "reviewer_role": "independent human reviewer",
  "review_date": "YYYY-MM-DD",
  "rationale": "Why this phrase carries the relation meaning in this exact form"
}
```

The normalized phrase sets in `trigger_review.phrases` and `primary_triggers` must be identical. Every phrase intersection between any two of train/validation/confirmation for the same label must have exactly one adjudication:

```json
{
  "label": "I",
  "phrase": "normalized exact phrase",
  "split_pair": ["train", "validation"],
  "decision": "ACCEPT_NECESSARY_CUE",
  "reviewer_role": "independent human reviewer",
  "review_date": "YYYY-MM-DD",
  "rationale": "Why reuse is semantically necessary and not an uncontrolled shortcut"
}
```

Use `REVISE_CANDIDATE` where reuse creates a shortcut concern; such a record deliberately blocks freezing until the candidate and its review are revised. No numeric overlap threshold is introduced. The exact trigger phrases are compared case-insensitively with punctuation/whitespace collapsed; the verbatim reviewed text remains preserved in each form's phrase list.

The freeze verifier must bind this amendment's SHA-256 in `source_hashes` and report the computed trigger inventories, cross-split intersections, and adjudication result. The verifier establishes artifact consistency, not the truth of the human review.
