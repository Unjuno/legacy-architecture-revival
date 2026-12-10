# Decision-conformance addendum — train-only preflight

Date: 2026-12-08. This addendum records a protocol-conformance issue found during report review. It leaves the preregistration, frozen parser, and original output unchanged.

## Three distinct records

1. **Frozen script output:** `FAIL_SOURCE_ALIGNMENT`, with exit code 2 and the unchanged 1,761 categorized error checks in `audit.json`.
2. **Conformance of the written preregistered decision:** `UNCERTAIN_IMPLEMENTATION_DEVIATION`. The written D clause did not explicitly require plural answer forms, and did not separately state the one-to-one actor-to-all-four-categories condition enforced by the frozen implementation. More substantially, it treated a later rewrite's exact source structure as a source-alignment oracle even though the pinned repository README says that rewrite cannot reproduce the original public dataset exactly. Thus the code's output is authentic for that implementation but cannot be called an unambiguous application of D or a failure of the released data. See [`SOURCE_RELATIONSHIP_ADDENDUM.md`](SOURCE_RELATIONSHIP_ADDENDUM.md) and the [source-history audit](../babi_task15_generator_lineage_audit_20261208_r1/REPORT.md).
3. **Post-hoc train-only diagnostic:** after singular/plural normalization, 1,000/1,000 answers match the two-edge composition; 13/250 worlds meet the pinned generator's one-to-one mapping property. This is exploratory internal consistency only and cannot repair the registered result.

The script output is retained verbatim. We do not relabel it as a preregistered inferential FAIL or PASS. No test data, other variants, models, or H1/H2/H3 outcomes were accessed. Task 15 remains a fallback candidate, and any follow-up needs a new protocol explicitly specifying morphology normalization, generator-structure criteria, exact source lineage or a project-authored generator, independent semantic adjudication, and a non-ceiling split.
