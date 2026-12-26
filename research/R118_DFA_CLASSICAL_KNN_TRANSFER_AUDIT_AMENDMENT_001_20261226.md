# R118 audit amendment 001

After the first independent audit passed, the verifier was strengthened to reopen each saved MLP artifact, check its recorded byte count and SHA-256, and replay its development predictions against the archived prediction arrays. This is an audit-only change: no task rows, fitted parameters, route decisions, metric, bootstrap, or threshold changed. The original audit is preserved in `independent_audit.json`.

The first strengthened run used absolute tolerance 1e-7 and stopped before producing an audit. A diagnostic found maximum differences of 3.58e-7 to 8.35e-7 between model replay values and the archived FP32 prediction arrays. This was a verifier tolerance mismatch after float32 storage. Attempt002 is preserved in `audit_attempt002.txt`. The corrected replay uses absolute tolerance 1e-6 and zero relative tolerance. Its output is written to `independent_audit_003.json`; the first passing audit and failed strengthened attempt remain preserved.
