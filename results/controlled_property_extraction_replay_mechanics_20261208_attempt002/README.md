# Extraction replay mechanics attempt 002

Status: **FAIL_MECHANICS**. The fixture initially stopped because the verifier exited before writing a report. A direct one-world probe captured the verifier error: per-world exact-graph comparison used starred tuple unpacking, yielding a list that was then used as a Counter key (`TypeError: unhashable type: 'list'`). No registered data or models were involved. The exact harness/verifier snapshots and diagnostic are retained; the verifier now converts the edge tail to a tuple. A corrected run will use a new attempt directory.
