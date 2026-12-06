# R63 H1 run 002 — interrupted before scoring

- Status: `NOT_RUN` (execution budget interruption; no predictions, fitted models, or metrics).
- Command used the frozen R63 train/dev data, MiniLM ONNX asset, and H1 runner.
- The process spent approximately 17 minutes in ONNX CPU embedding (`embed`, batch size 32) before being interrupted. It was active at approximately 3 CPU cores and 986 MB RSS; no hang, data error, or model error was observed. The traceback ends in `session.run` with `KeyboardInterrupt`.
- Only `models/cue_parser.json` was written. This partial artifact is preserved. No score may be inferred from this attempt.
- The next preregistered execution retains all data, features, labels, encoder, heads, seeds, thresholds, and evaluation. Only offline embedding batch size increases to reduce invocation overhead; see addendum 004, registered before the rerun. Batch-one serving timing remains unchanged.
