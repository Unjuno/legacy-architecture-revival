# R83 review-gate smoke attempt 001

Date: 2026-12-08. Status: `FAIL_IMPORT_PATH`; no review-gate cases ran.

Command: `python scripts/smoke_r83_review_gate.py` from the repository root. The first temporary harness failed at import because Python did not include the repository root when invoked by script path (`ModuleNotFoundError: No module named 'experiments'`). No files were written by the harness, no models/data were touched, and no review artifacts were created. The harness was corrected to add the repository root to `sys.path`; see attempt 002. This failed attempt is preserved rather than overwritten.
