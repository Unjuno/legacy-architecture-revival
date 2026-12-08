# Controlled property-inheritance implementation audit 023

Date: 2026-12-08. Scope: profile-only warm-up artifact boundary. This is an author-side implementation check, not an independent source review.

The route runners previously wrote each warm-up's full per-query timing group list into the route report under a field named `timing_groups_discarded`. Those rows were not merged into registered `timing_records.jsonl`, but they remained in the raw route report. The route code now discards prediction/extraction/timing payloads after execution and records aggregate wall time, process CPU time, and integer counts only. H1 counts prediction, extraction and timing rows; H2/O count their route outputs; H3 records predictions and timings. Count fields now explicitly use `_count_discarded` to distinguish counts from row payloads. No profile row payload is retained in the report.

The modified modules compile, and the existing synthetic manifest and gate mechanics remain unaffected. No registered world or model route was opened. This does not assess actual warm-up timing, production resource usage, or H1/H2/H3 outcomes. Exact-commit second-person source audit and integrated run remain outstanding.
