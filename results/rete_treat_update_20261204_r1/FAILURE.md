# R6 update diagnostic r1 — failed run

Status: **NOT_RUN / RUNNER_ERROR**. The runner stopped during seed 11 before any method record or timed result was emitted. The first workload JSON is retained as generated. No metric is valid.

Cause: `make_workload` shuffled the fact list and later treated a fact ID as a list offset while selecting deletions. The deletion event could therefore refer to a different fact ID than the one removed from the live-ID set, producing a delete-missing-fact exception.

Correction: resolve event IDs through a dictionary keyed by immutable fact ID. The corrected rerun uses a new `r2` output directory; this failed archive and its partial input are not overwritten. The preregistered workload sizes and decision rules are unchanged.
