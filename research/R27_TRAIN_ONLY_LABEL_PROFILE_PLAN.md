# R27 train-only target-label/group profile

Status: **FROZEN TRAIN-ONLY DATA PROFILE; no model fitting, validation split scoring, test access or graph execution.** This profile follows the already viewed train CSV and is descriptive, not blind evidence.

## H/T/D/C/U

- **H:** The released official `template_id` may merge queries that differ in schema semantics; a value-stripped full Cypher AST is therefore a more defensible exact-structure target. Among those labels, enough exact query-value groups may exist for within-class train-only validation without putting the same grounded query in both folds.
- **T:** For only the pinned `zograscope_train_v1.csv`, parse each gold query with the frozen train grammar, replace each literal string value with one sentinel, hash the canonical AST, and count classes, exact raw-query groups per class, mapping to official `template_id`, and duplicate raw NL groups. An independent verifier uses a separately written regex-based literal replacement over raw query text and independently recomputes the aggregate mapping/counts.
- **D:** PASS_PROFILE if both implementations agree on 444 full schema-preserving skeleton labels, 400 labels have at least two distinct grounded-query groups, these cover 2,803/2,905 rows, each skeleton maps to one official ID, 85 official IDs map to multiple skeleton labels, and duplicate NL groups do not cross skeletons or query-value groups. This sets up a feasible in-class grouped split; it does not score a parser.
- **C:** This only profiles output-label support and safe fold construction. No model, teacher, WFST, or H1/H2/H3 result is produced.
- **U:** It uses the published train member after prior candidate profiling and grammar work. It does not show that a parser can learn/compose these labels or that the public IID/compositional split has equivalent distribution.

Only the official train file at repo commit `b2f91718b1324fdf8c759131d0d7c47c0eb33373` is admissible (SHA-256 `b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d`, Git blob `f126b8ad663ca81c37547650efad99247a4288ce`). Read it with `io.StringIO` so embedded newlines are preserved. No evaluation CSV or Pole graph dump may be accessed.

## Consequence for any later fit

Do not use official `template_id` as the complete output label: it omits schema-level distinctions. For a train-only IID-style parser feasibility screen, group all rows with the same exact raw `mr` (including its entity values) and assign whole query groups within each value-stripped AST label; classes with only one exact-MR group remain training-only and are excluded from the validation metric. Keep repeated exact NL strings in one partition. Report both eligible-class macro accuracy and row micro accuracy. This screening split does not replace or authorize any official test use.

## Registered profile outcome

**PASS_PROFILE; independent aggregate audit PASS.** There are 444 value-stripped full-AST labels. Official `template_id` merges multiple schema-specific outputs for 85 IDs and must not be used as the full query target. 400 labels with at least two distinct exact `mr` groups cover 2,803/2,905 rows for within-label, exact-query-grouped train/validation folds; 44 labels / 102 rows remain train-only. Two duplicate NL groups stay within one skeleton and exact query-value group. See [profile result](../results/zograscope_target_label_profile_20261205_r1/README.md). This only establishes a split and label profile. H1/H2/H3 remain NOT_RUN. Next: freeze a small train-only parser feasibility plan with the raw NL input, an exact target/decoder, grouped folds, and explicit candidate/baseline gates.
