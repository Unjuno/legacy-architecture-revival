# R21 search comparison r2: incomplete attempt

Status: **INCOMPLETE_BUDGET_STOP; no timing decision; not confirmatory.** The registered plan called for 100 fresh synthetic graph instances and ten paired full-route repetitions per instance. The runner generated all 100 serialized graph inputs and completed paired correctness/work/timing records on only 9 instances before interruption. The independent direct-regex verifier reports PARTIAL_PASS on those nine records. No aggregate speed claim or hypothesis decision is made.

The attempt exposed an output-scaling cost: candidate signatures enumerate every Table-3 pair. The largest completed instance produced 2,596,368 candidate records. At that point the runner had made no forward progress for over a minute on the next case while consuming one CPU core. The measured partial rows are preserved but excluded from any later variant. All 100 generated inputs are retained with SHA-256 values in `inputs_manifest.json`; `metrics.json` contains the nine completed rows and `verification.json` records the independent partial audit.

The separate [r1 archive](../faustus_r21_search_comparison_20261205_r1/README.md) had a queue deduplication bug and peaked at approximately 1.9 GB RSS. It was terminated before recording any completed metric row. It is invalid and excluded.

This is not evidence for either architecture. The next study will change the candidate representation to a factored concept/property marker-set output, freeze fresh seeds and a new independent validator, and benchmark the factored output path separately from candidate-pair materialization.
