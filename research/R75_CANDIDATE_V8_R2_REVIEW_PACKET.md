# R75 candidate v8 r2: independent semantic review packet

Status: **DRAFT ONLY; 140 independent human reviews are still required. No corpus rows generated.**

## Reviewer task

Review every exact form in [`R75_CANDIDATE_V8_R2_REVIEW_WORKBOOK.csv`](R75_CANDIDATE_V8_R2_REVIEW_WORKBOOK.csv). The candidate contains 28 lineages × five Norvig Table 1 relations (`I,D,S,C,F`) and is authored in [the registry](../experiments/faustus_r75/template_registry_candidate_v8_r2.json). The form builder and mechanical audit are available in `scripts/build_faustus_r75_candidate_v8.py` and `scripts/verify_faustus_r75_template_registry.py`.

For every row, record:

1. Whether an ordinary English reader would infer the registered single directed edge.
2. Whether its direction and source/target roles are correct.
3. Whether the sentence also asserts another primitive edge or presupposes an unstated fact.
4. Naturalness on a 1–5 scale, with rationale for 1–2.
5. Whether the registered non-entailments are accurate; list a correction or rewrite where needed.

Review `C` and `F` as a paired contrast: `C` targets an admissible filler **type** and makes a universal range claim; `F` targets a specific actual filler **object**. Review `I` and `D` as a paired contrast: instance membership versus subclass ordering. Flag existential presupposition, generic/plural ambiguity, class-individual ambiguity, metaphorical inclusion, and ambiguous argument direction. Every form must state one primitive edge only.

The reviewer must be a human who did not author the candidate. The authoring agent's own review, automated checks, lexical audits, or model judgments cannot satisfy this requirement. Preserve the completed original workbook, reviewer identity/role and date, notes, disagreement, and all revisions. If a form changes, create a new candidate version and rerun the full data-free audit; do not overwrite v8 r2.

## Current mechanical evidence

The data-free validator reports 140 distinct normalized forms, no ≥0.90 cross-lineage near-duplicate triggers, and no old R1 cue substring overlaps. The label-exclusive word count is 142; this is descriptive because distinct relations require some distinct lexical realization and no registered cutoff exists. The validator returns `FAIL_DO_NOT_GENERATE` solely because the registry is a draft and all 140 human decisions are pending. It is not a corpus or model result.

Candidate v8 r1 is preserved separately after four old-cue substring hits. Candidate v8 r2 rewrites those four forms; its full report and checksums are archived under `results/r75_template_candidate_v8_20261206_r2/`. No train, validation, confirmation, model-output, or evaluation examples have been generated.
