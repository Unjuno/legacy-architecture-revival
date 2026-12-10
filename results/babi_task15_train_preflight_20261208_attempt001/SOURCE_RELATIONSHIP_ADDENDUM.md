# Source-relationship addendum — train-only preflight

Date: 2026-12-08. An independent source-history audit found that the pinned `facebookarchive/bAbI-tasks` repository describes itself as a **rewrite** of the original generator for the public bAbI dataset and explicitly says the rewrite cannot reproduce the exact same dataset. The original-author v1.2 loader points to the task-generation repository but does not bind the English Task 15 archive member to an exact source commit.

Therefore the unchanged frozen parser output `FAIL_SOURCE_ALIGNMENT` means only that this train member differs from the inspected rewrite's coded exact-shape assumptions. It does **not** establish that the released data are invalid, that the intended two-edge semantics fail, or that the archive is misaligned with its actual original generator. The preregistered D rule did not account for the repository's explicit rewrite limitation, so the existing written-decision conformance remains `UNCERTAIN_IMPLEMENTATION_DEVIATION`.

The first-party documentation/history and precise source hashes are archived in the [generator-lineage audit](../babi_task15_generator_lineage_audit_20261208_r1/REPORT.md). No extra data member was opened; this addendum does not alter the frozen parser, `audit.json`, or post-hoc diagnostic.
