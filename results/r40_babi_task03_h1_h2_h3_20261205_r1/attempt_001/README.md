# Attempt 001 — verifier invocation failure

The first independent-audit invocation was:

```bash
.venv-r40/bin/python scripts/verify_r40_babi_task03.py --split eval
```

It exited before writing an audit report with:

```text
ModuleNotFoundError: No module named 'experiments'
```

The verifier unpickles fitted models whose classes are under the `experiments` package. The invocation omitted the repository root from Python's import path. No model fitting, validation scoring, or result-file changes occurred in this failed attempt. The frozen verifier was then run with `PYTHONPATH=.`; the complete independent replay passed and is archived as `independent_audit_eval.json`. This attempt is preserved as a tooling failure, not an excluded experimental result.
