# R75 v8 r7 trigger-metadata audit addendum

Date: 2026-12-06. This addendum supplements but does not replace the frozen r7 review packet or blank workbook. It makes no review decisions, changes no template, and does not authorize data generation.

## Finding

The r7 registry's `primary_triggers` field contains one identical trigger set per relation label, repeated for every template in that label. For all five labels, same-label trigger-set Jaccard overlap is 1.0 across train/validation/confirmation. The sets are therefore label-level cue inventories rather than per-form primary lexical trigger annotations.

Of 140 templates, 130 contain at least one declared trigger as an exact surface token and 131 contain at least one under the audit's conservative exact-or-simple-suffix match (`s`, `ed`, `ing`). Nine forms have no declared-trigger surface match under that rule. Synonyms or inflections outside that rule may still express the relevant relation; this is a metadata audit, not semantic judgment.

The pre-registered [registry audit specification](R75_TEMPLATE_REGISTRY_AUDIT_SPEC.md) requires primary trigger(s) per exact form and cross-split trigger reuse reporting. The r7 field does not currently meet that per-form requirement. This does not automatically reject the wording or establish leakage. It does mean reviewers should see and consider the actual surface text and cue distribution, rather than treating the repeated list as row-specific evidence.

## Reviewer use

The machine-generated [`trigger_surface_audit.csv`](../results/r75_v8r7_trigger_metadata_audit_20261206_r1/trigger_surface_audit.csv) lists each exact r7 form, its declared inventory, matched surface tokens, simple-inflection matches, and unmatched terms. Treat it only as a review aid. A qualified independent reviewer should identify which word or phrase, if any, actually carries the relation meaning in that exact form; they may record changes and rationale in the review notes or a separate additive trigger adjudication table. Do not mark any decision approved based solely on this audit. A blank 140-row [trigger/tag worksheet](../results/r75_v8r7_trigger_tag_worksheet_20261207_r1/README.md) now provides explicit cells for per-form primary phrases and linguistic tags; its label-level inventory and surface-match reference columns follow the review fields and are not proposed answers.

The original r7 candidate, workbook, and packet remain preserved unchanged. If the reviewer or authors decide the registry metadata must change, create a new additive candidate version and rerun the bound mechanical audit before generation. All 140 semantic reviews remain pending; status remains `FAIL_DO_NOT_GENERATE`.

See the complete [metadata audit report](../results/r75_v8r7_trigger_metadata_audit_20261206_r1/README.md) and its raw JSON/checksums.
