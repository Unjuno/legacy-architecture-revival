# SHRUTI-CM5 mapping/traffic proxy r1

Status: **MAPPING_AUDIT_FAIL / IMPLEMENTATION_ERROR**. This is a project-authored synthetic logical-work and message-count diagnostic, not an H3, latency, CM-5 or SHRUTI runtime result.

The frozen runner at `3ffa66ca1e25fb23cb65086af110f5818534e1ff` produced 92,160 rows across 20 theories, three logical partition counts, three placement policies and 512 queries per theory. All four raw input/output hashes validate. However, independent answer comparison found **819 depth-limited answer mismatches** against a separate bounded bottom-up closure. The bug suppresses a repeated `(predicate, entity)` state even if the later route reaches it at a shallower depth. The placement tradeoff counter passed 60/60 cells but is invalid because the query traces are not semantically correct; do not interpret its load/message values as registered evidence.

The r1 predictions, traces, summaries, and failing `verification.json` remain preserved without modification. The frozen protocol's implementation amendment and fresh r2 path are recorded in [`research/R3_SHRUTI_CM5_MAPPING_COST_PLAN.md`](../../../research/R3_SHRUTI_CM5_MAPPING_COST_PLAN.md). The corrected traversal tracks the shallowest depth reached and the independent verifier checks answers against a separate bottom-up oracle. Official validation data or external models were not used.
