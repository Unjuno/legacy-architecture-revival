# Post-run adjudication: H2 resource contamination

This addendum preserves the frozen computation in `analysis.json` and records the protocol-level interpretation after inspecting the frozen worker metadata.

The registered H2 computation mechanically labels the joint gate `FAIL`, because `runtime_modules.spacy` is true for C. Investigation found the runner's shared freeze check imports spaCy (`installed_model_tree_hash()`) before each method's worker executes. As a result, all workers—including C, F and G—have `spacy: true` and identical `process_peak_rss_bytes: 500432896`. This does not represent an isolated runtime footprint and makes the registered runtime-dependency and memory checks uninterpretable. The raw `analysis.json` must not be edited; the research decision for H2 is **NOT_RUN** pending a clean independently frozen measurement.

The observed C/D latency ratio and accuracy remain archived descriptive measurements. They do not establish a spaCy-free deployment speedup. Validation has been accessed and must not be reused for selecting or tuning a corrected runner. A future confirmation needs a new, independently preregistered data split and a freeze guard that verifies hashes without importing target runtime packages in worker processes.
