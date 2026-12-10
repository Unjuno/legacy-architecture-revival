# R86 throughput unit correction

The original verifier report [`../report.json`](../report.json) is preserved unchanged. Its speed ratios, confidence intervals, accuracies and H3 decision are valid, but the descriptive `marker_throughput_qps` and `gnn_seed_macro_throughput_qps` fields used nanoseconds as seconds and were low by a factor of 1,000,000,000.

[`../report_corrected.json`](../report_corrected.json) recomputes only those QPS fields directly from the 112 raw `request_total_ns` records in the benchmark report. The H3 decision remains `H3_PASS_NARROW_SYNTHETIC_TASK`; no quality, timing, bootstrap, or acceptance value changed. The original and corrected report hashes, source code, and method are recorded here.
