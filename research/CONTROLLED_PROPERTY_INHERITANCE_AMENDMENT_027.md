# Controlled property-inheritance Amendment 027: streaming output aggregation and parent RSS

Registered 2026-12-08 before implementation changes and before registered data generation or task outcomes. This is a complete-path resource-accounting correction only. It does not change hypotheses, routes, inputs, fitted models, estimands, thresholds, or confirmation rules.

## H / T / D / C / U

- **H:** Combining route outputs by retaining every decoded row in the orchestration process creates avoidable memory growth; streaming JSONL bytes to combined artifacts will preserve exact records with bounded aggregation memory. Recording both orchestrator and child high-water RSS will expose this previously omitted process path.
- **T:** Replace parent-side `read_jsonl()` accumulation with bounded chunk streaming from each child JSONL to the combined file. Require newline-delimited child files to end on a complete line; count rows incrementally. In run accounting, record parent-process and waited-child `ru_maxrss` separately and a conservative sum as an upper bound for sequential parent-plus-child peak RSS. Compare streamed bytes and counts against a small independently constructed legacy serialization fixture. This fixture must contain no registered/generated task data and load no route model.
- **D:** The mechanics check passes only if bytewise combined outputs equal canonical legacy serialization for multiple route files, row counts match, incomplete line endings fail closed, and RSS fields are present, finite nonnegative integers with `conservative_parent_plus_child_peak_rss_kib == parent_peak_rss_kib + child_peak_rss_kib`. Profile-only result remains separate from route-scored output.
- **C:** Kernel RSS high-water marks are process-level measures; the parent-plus-child sum is a conservative bound, not the exact instantaneous process-tree peak. It can overestimate when maxima occur at different times. Streaming should reduce parent memory but does not establish lower architecture cost or model quality.
- **U:** This does not replace the independent exact-commit source audit or complete temporary run required before registered development generation. No full production memory/time measurement, data, model, or H1/H2/H3 result is authorized by this amendment.

## Rationale and scope

The integrated runner previously loaded each child's `predictions.jsonl`, `extractions.jsonl`, and `timing_records.jsonl` into Python dictionaries, extended parent lists across all route pairs, then serialized the complete lists again. Registered output volume can therefore be a material parent RSS path not covered by isolated child-route RSS profiles. The amendment removes that redundant accumulation while preserving child artifacts and full combined replay inputs. Parent and child `ru_maxrss` values are reported independently; the sum is explicitly a conservative bound under sequential child execution, not an observed simultaneous peak.

No registered task worlds or route outputs are accessed during this amendment's mechanics validation. Overall objective ACTIVE / NOT COMPLETE.
