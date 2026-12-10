# R101 pilot 002 author-side source audit — attempt001

Date: 2026-12-10. Status: **BLOCKING LABEL-AUDITOR AND SCORE-REPLAY SOURCE DEFECTS CORRECTED; INDEPENDENT REVIEW PENDING; NO PILOT-002 DATA GENERATED.**

Static scope tracing showed `scripts/audit_r101_teacher_pilot002_data.py::audit_labels` accessed `closure_map` for each saved query without defining it in that function. A same-named local inside `replay_label_queries` is not visible to `audit_labels`, so the registered label audit would raise `NameError` before completing its first graph.

The correction computes `closure(original['edges'], program)` once per graph immediately before checking query labels. A second defect was found in score replay: archived predictions were scored against their own saved labels/strata and did not require exact graph/query coverage or match inputs to source requests. The scorer now records source/relation/target; replay checks exact IDs, input identity, audited target and stratum, finite logits, and threshold consistency against source files. The independent closure remains separate from production `closure_depth`.

No pilot-002 input rows or labels were created or inspected, and no model was loaded. `source_audit.json` records both findings, the pre-correction commit and corrected file digests. `SOURCE_SHA256SUMS` binds the changed source and review documents. The frozen source inventory still contains 28 files, including the changed auditor. Any prior freeze/attestation would be stale; the corrected exact commit requires a new independent review before data generation.

Reproduction boundary: inspect `audit_labels` in the bound source file and verify the local assignment precedes the loop containing the target lookup. The full task data, label generation, teacher, and H1/H2/H3 were not executed.

Overall objective remains **ACTIVE / NOT COMPLETE**.
