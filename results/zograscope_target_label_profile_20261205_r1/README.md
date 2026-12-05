# R27 train-only Cypher target-label profile

**PASS_PROFILE; independent aggregate audit PASS.** No model was trained or scored; no validation/test CSV or Pole graph dump was accessed. This profile follows earlier train-only inspection and is descriptive, not blind evidence.

On 2,905 rows from the pinned train CSV, replacing only literal string values in the gold Cypher AST yields **444 schema-preserving output skeleton classes**. The official `template_id` is too coarse to serve as the full exact-program target: 85 official IDs each map to multiple schema-preserving skeletons, while each skeleton maps to one official ID. This happens because official templates anonymize schema-level names as well as values.

For an IID-style train-only parser screen that keeps exact grounded query strings out of both sides, assign complete raw-`mr` groups within each skeleton label:

- 400/444 labels have at least two distinct exact query groups and can appear in both train and validation.
- Those labels cover 2,803/2,905 rows (96.49%).
- The remaining 44 labels / 102 rows have one exact query group and remain in training only; they cannot supply a leakage-safe held-out query-group example while preserving their label in train.
- There are two duplicate NL groups; neither crosses skeleton labels or exact query-value groups, so both can stay intact in one fold.
- The AST class row-support histogram is: 1:3, 2:24, 3:17, 4:13, 5:37, 6:69, 7:139, 8:99, 9:43.

The independent verifier recomputes the output-label/group profile directly from raw train query text using a separate regex-based value replacement rather than the AST parser. It matches every aggregate field. The source SHA-256 is `b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d`; source Git blob `f126b8ad663ca81c37547650efad99247a4288ce`. Neither NL nor Cypher text is archived here.

This profile defines a feasible grouped validation protocol but says nothing about whether a parser can learn or compose the structures. H1/H2/H3 and query execution remain NOT_RUN. See [profile plan](../../research/R27_TRAIN_ONLY_LABEL_PROFILE_PLAN.md), [`train_profile.json`](train_profile.json), and [`independent_audit.json`](independent_audit.json).
