# SHRUTI-inspired query scale confirmation — r1

**Correctness: `QUERY_AUDIT_PASS`. Registered efficiency screen: `FAIL_NARROW_SCREEN`.** The run covered 40 cells × 500 queries, with two isolated workers per cell. The corrected independent verifier matched all 40,000 saved answer/proof rows against a separate hash-indexed relational oracle and validated the input generator, operation counters, timing records, phase IDs, and raw checksums. The initial verifier failure is preserved in `verification.json`; it checked the wrong reserved entity IDs. The authoritative corrected audit is `verification_final.json`.

For the primary complete-path latency ratio (phase-coded / indexed tuple), the mean over 40 cells was **1.155** (15.5% slower for phase coding); the preregistered seed-cluster bootstrap 95% interval was **1.082–1.228**. The query-only batch median ratio was 0.983 with interval 0.947–1.014, which includes 1. Peak RSS ratio was 0.9997 with interval 0.9990–1.0002. Full-capacity operation totals tied exactly: 310,803 index probes, 1,848,072 bucket visits/partial extensions, and 12,179 proof paths per method. Under the frozen decision rule, the complete-path interval above 1 makes this a narrow screen fail. The marker-inspired code does not show an efficiency advantage in this workload; this is not evidence against every SHRUTI implementation.

The experiment is a synthetic single-host triple-join comparison, not source-faithful SHRUTI, a CM-5 reproduction, H1/H2, or broad H3 evidence. It tests only integer IDs versus tuple-string keys for the same indexed join. Raw input and execution files are covered by `SHA256SUMS`; analysis and audit files are covered by `ANALYSIS_SHA256SUMS`.

Reproduce the run and audit with:

```sh
python experiments/shruti_cm5/query_confirmation.py --run results/shruti_query_confirmation_20261204_r1 b106cba36a7929358af86111123df6b18e21efb9
python scripts/verify_shruti_query_confirmation.py results/shruti_query_confirmation_20261204_r1 --output verification_final.json
python scripts/analyze_shruti_query_confirmation.py results/shruti_query_confirmation_20261204_r1
```

Environment: Python 3.12.14, Linux x86_64, AMD EPYC 9V74, five logical CPUs allocated to the workspace, standard-library Python, no accelerator. Worker startup is excluded from measured latency.
