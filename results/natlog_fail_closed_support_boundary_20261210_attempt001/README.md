# NatLog support-boundary probe — attempt 001

Status: **NOT_RUN_LAUNCH_ERROR**. The command invoked the file path directly, so Python omitted the repository root from `sys.path` and import of `experiments.natlog_h1...` failed before model loading or case execution. `run.json` is the empty redirected output and is retained. No data were accessed. Rerun attempt002 used module invocation.
