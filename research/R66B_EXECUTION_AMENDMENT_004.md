# R66b execution amendment 004 — JSON-safe RSS evidence keys

Date: 2026-12-06. Amendment 003 fixed the report-writing indentation. The subsequent replay computed all frozen gates, then stopped during JSON serialization because the diagnostic RSS map used `(route, seed)` tuple keys. No adjudication report was written, and no evaluation or RSS inputs changed. The failed command is preserved under `results/r66b_r65_transfer_scale_20261206_r1/evaluation/adjudication_attempt_002/`.

The correction maps each tuple to a stable `route_seedN` JSON object key before report serialization. This changes only report representation. `py_compile` is required before replay; the exact same audited immutable inputs and frozen thresholds are used. No score result should be stated until replay writes the adjudication report successfully.
