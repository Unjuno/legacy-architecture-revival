# LogicNMR source-pool enumeration attempt 002

**Outcome:** `NOT_RUN; RUNNER_IMPORT_FAILURE`.

The pre-registered source-derived fact-pool enumeration did not start: direct script invocation could not import the sibling project module because the repository root was absent from `sys.path`. No extension cases were evaluated, and no semantic result is inferred. This failed attempt is preserved with the initial runner snapshot, empty redirected stdout, and full error in [`stderr.txt`](stderr.txt).

## Recovery

Attempt003 adds the repository root to the script import path, then runs the identical frozen enumeration. See the source-pool preregistration [amendment001](../../research/LOGICNMR_SEMANTIC_ENUMERATION_AMENDMENT_001_20261210.md).
