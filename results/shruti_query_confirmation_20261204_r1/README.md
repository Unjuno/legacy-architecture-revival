# SHRUTI-inspired query scale confirmation — r1

Status: **pending corrected independent verification**. The preregistered run completed 40 cells × 500 queries with two isolated workers per cell. The first verifier produced failures only because its reserved-entity assertion used `e18/e19`, while this confirmation plan reserves `e126/e127`. It reported no query, proof-count, operation-count, timing, or hash mismatches. Preserve `verification.json` as the first failed audit attempt; the corrected verifier will write `verification_final.json` without changing the execution rows.

Do not interpret performance until the corrected audit and preregistered analysis are complete. The study is a synthetic single-host triple-join comparison, not source-faithful SHRUTI, a CM-5 reproduction, H1/H2, or broad H3 evidence. Raw input and execution files are covered by `SHA256SUMS`.
