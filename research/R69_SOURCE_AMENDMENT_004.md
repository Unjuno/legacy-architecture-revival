# R69 source amendment 004

The first independent development replay reproduced every prediction and bootstrap value, then flagged timing coverage solely because the flat route sample list is repeat-major while `cluster_samples_ms` is grouped graph-major. Both contain the same timing measurements. The failed audit result is archived in `development_evaluation/program_6713_q8_rerun1/replay.json` and its attempt record is `development_evaluation/attempt_005/attempt.json`.

Amendment: verify three timings per graph and equality of the sorted multisets of flat and grouped timing values. This fixes audit ordering only; timings, bootstrap calculation, thresholds and inference remain unchanged. No confirmation data have been generated.
