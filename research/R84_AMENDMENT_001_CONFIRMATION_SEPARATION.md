# R84 amendment 001: separate confirmation inputs and gold

Registered 2026-12-07 before any R84 data generation, training, prediction, or timing. This amendment changes only confirmation serialization and access order. It does not change H3, the workload, sample counts, model, gates, or statistics.

## Reason

The frozen R84 protocol needs positive-depth and answer-stratified query sets for cluster diagnostics and query-density timing. Storing strata/depth labels in the same confirmation JSON consumed by the inference runner would create an avoidable label-leakage path. Separate the serving inputs from evaluation metadata.

## Amendment

- `confirm_inputs.jsonl` contains the graph and query IDs/fact sets/targets only. It contains no answer label, shortest depth, stratum, or label-bearing key.
- `confirm_gold.jsonl` contains query IDs, labels, shortest depths, strata, and hashes; it is reserved for the evaluator and independent verifier.
- `timing_subsets.jsonl` contains only the preregistered Q=1/16/64/256 query-ID subsets. The inference route receives the corresponding raw query inputs, never the gold record.
- The evaluator records prediction-file hashes before joining gold outcomes. The independent verifier checks exact input/gold ID coverage, regenerates labels with a separate BFS implementation, and verifies all hashes.

## Decision and preservation

No R84 examples or outputs had been generated when this amendment was added. The original plan remains available in Git history; the amended [R84 plan](R84_MULTISTEP_MARKER_H3_PLAN.md) is authoritative for code and data generation. No gate may be changed after any R84 model is fit or confirmation is generated.
