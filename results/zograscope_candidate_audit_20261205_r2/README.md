# R27 corrected train-only source profile r2

**Status: metadata/profile correction only. No model fit and no validation/test/graph payload access.**

The initial R27 profiler supplied `text.splitlines()` to Python's CSV reader. That loses physical newlines inside quoted fields; it happened to produce the same aggregate profile values for this member, but it is not a safe general CSV reader and led the first mechanics runner to corrupt query strings. This r2 profile uses `io.StringIO` to preserve quoted embedded newlines. The source SHA-256, Git blob, row count, field counts, template/query/type counts, multi-`MATCH` distribution and reported-vs-unique-node counts match the initial aggregate profile. Treat this output as authoritative; retain the original [candidate profile r1](../zograscope_candidate_audit_20261205_r1/README.md) unchanged as history.

Only the official train CSV at `interact-erc/ZOGRASCOPE` commit `b2f91718b1324fdf8c759131d0d7c47c0eb33373` was read. No other CSV member or Pole graph dump was accessed. The file is 1,514,016 bytes, SHA-256 `b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d`, Git blob `f126b8ad663ca81c37547650efad99247a4288ce`. Aggregate-only JSON is in `train_profile.json`; it contains no sample text or query strings.
