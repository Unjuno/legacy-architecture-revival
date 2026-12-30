# R69 source amendment 001

The original R69 source freeze is commit `3e8eecc`; an import-path correction and failed setup archive are in `365cfc8`. Before any development result was saved, the first scoring attempt processed seed 41 in memory and failed while loading seed 53 because the shared MLP loader reset PyTorch inter-op threads more than once per process. This did not inspect confirmation data and produced no metrics or prediction artifact. The failed attempt is preserved at `results/r69_query_density_20261206_r1/development_evaluation/attempt_003/attempt.json`.

Amendment: initialize deterministic PyTorch CPU thread settings only once per process. This is an execution reliability fix; the routes, artifacts, generated data, predictions, registered thresholds, timing repeats, and bootstrap design remain unchanged. Source hashes are refreshed before development scoring resumes. Confirmation data remain ungenerated.
