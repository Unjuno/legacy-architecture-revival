# R69 source amendment 002

Before confirmation generation, analysis-output sizing identified that serializing every value from 10,000 bootstrap draws for both accuracy and latency in every program × seed × Q cell would produce tens of gigabytes of redundant derived JSON. R69 keeps the frozen 10,000 resamples, all per-cluster accuracy and latency samples, point estimates, confidence intervals, and the deterministic bootstrap seed. The full set of derived draws is recomputed by `scripts/replay_r69.py` and compared by its interval and point summaries; it is not duplicated in the result files.

This storage-only amendment does not change bootstrap sampling, thresholds, data, models, routes, or hypotheses. No confirmation data have been generated or scored.
