# R73 post-run audit attempt 001

This first integrity-auditor invocation failed on its own row-schema bug (`answer` versus `gold`) before writing an adjudication output. It did not rerun an extractor or model and did not change the preserved R73 worker results. The exact failure is in `attempt_001_failure.json`. A corrected audit is run separately in a new output directory.
