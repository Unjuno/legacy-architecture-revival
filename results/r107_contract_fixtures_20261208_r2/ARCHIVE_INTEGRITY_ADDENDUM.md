# Archive integrity addendum — attempt 002

Attempt 003 adds fixed known-answer values to the live fixture runner, so attempt 002's original `SHA256SUMS` references live paths that have since changed. The original attempt-002 report and manifest remain unchanged. The exact helper and runner from commit `f7ae6e6` are snapshotted under `source/`; `SOURCE_SNAPSHOT_SHA256SUMS` binds those snapshots and the original report. An isolated execution from those snapshots reproduced the original attempt-002 JSON report exactly. Do not overwrite the current attempt-003 runner with these archived files.
