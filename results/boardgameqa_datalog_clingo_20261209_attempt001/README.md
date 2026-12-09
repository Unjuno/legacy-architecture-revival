# Datalog/clingo fixture cross-check — attempt 001

Status: **`FAIL_HARNESS`; NO SEMANTIC RESULT.** The first run crashed on the first fixture while dereferencing an expired clingo `Model` handle. No query result was produced and no benchmark data was accessed.

The original failure is preserved in [failure.txt](failure.txt). The runner now copies symbols while each model handle is live. See [attempt002](../boardgameqa_datalog_clingo_20261209_attempt002/README.md) for the corrected attempt; attempt001 is not overwritten or counted as a pass/fail for the semantics hypothesis.
