# R75 v8 r9 author-side direction prescreen — attempt001

Date: 2026-12-10. Status: **AUTHOR-SIDE RED-FLAG FOUND AND REVISED; INDEPENDENT REVIEW STILL REQUIRED; NO DATA GENERATED.**

## H / T / D / C / U

- **H:** The r8 candidate contains an authored D-form whose surface may describe a parent→child link, opposite the registered child/subclass→parent/superclass direction. Revising the wording before external review can remove a known author-side ambiguity without substituting for human judgment.
- **T:** Inspect only the project-authored r8 registry, compare D-form wording to the registered role/source direction from Norvig Table 1, create an additive r9 candidate changing only the flagged string, regenerate blank review aids, and run the registry's fail-closed audit. Do not generate data or fit models.
- **D:** The author-side prescreen flagged `R75V8-L020-D` (“connects general class b to its narrower subclass a”) as potentially reverse-directed. R9 changes it to “narrower class a is a descendant of general class b.” Candidate identity checks confirm this is the only text edit. All 140 semantic reviews, trigger/tag reviews, and 66 overlap adjudications remain pending; registry audit must continue to fail closed.
- **C:** “Connects” may be interpreted as non-directional association, so the old sentence is not proven wrong. “Descendant” is clearer but still requires an independent reviewer to decide whether it naturally entails the registered primitive relation. The remaining 139 forms were not given human semantic approval by this screen.
- **U:** No generated stimuli, labels, model outputs, query results, benchmark data, or efficiency measurements. The diagnostic does not estimate whether representation learning can help or whether H1 can pass.

## Observed evidence

R8's `R75V8-L020-D` text was “The taxonomy connects general class `{b}` to its narrower subclass `{a}`.” Its registered roles are `source=subclass {a}` and `target=superclass {b}`. Because `connects B to narrower A` can imply a directed parent-to-child edge, the author revised only that wording to “In the taxonomy, narrower class `{a}` is a descendant of general class `{b}`.” No truth condition, roles, split, row counts, task threshold, or execution mechanism changed.

The r9 candidate is derived from exact parent r8 hash `d6725c732762b77d78f6947af44bc0aae6928c069b74d922d2ec2f9f8b3e0bdc` and has SHA-256 `c81ba0b8303629c50600d3b947d9f9a25e1d4dc8541908e7eb429da9e4b88704`. Its review bundle has 140 semantic rows (60/40/40 by split), 140 trigger/tag rows, and 66 trigger-overlap rows. Reviewer-answer cells are blank. The data-free registry audit returns `FAIL_DO_NOT_GENERATE` as expected because the candidate is a draft and lacks all independent review decisions; this failure is the intended safety state.

## Scope and next action

This screen is author-side candidate repair, not the independent review required by the packet. It does not authorize or run the R75 data generator, H1 runner, model loading, or any confirmation access. The next substantive R75 step is an independent review of the **r9** hash, with all semantic, trigger/tag and overlap forms completed and reviewer identity/conflict declared. Until that returns, R75 remains pre-data and H1/H2/H3 are not evaluated by this candidate.

Review instructions: [R75 v8 r9 packet](../../research/R75_CANDIDATE_V8_R9_REVIEW_PACKET.md). The candidate and blank worksheets are the exact source-bound targets linked there.
