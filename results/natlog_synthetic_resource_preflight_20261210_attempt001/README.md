# Synthetic resource preflight attempt001

Status: **PARTIAL_PASS_TIMING_ONLY_RSS_NOT_ISOLATED**. The timing workload completed five seeds for dense and sparse heads, plus parser and lookup microprofiles, but it did not meet preregistered per-arm RSS isolation or replay requirements. Attempt002 supersedes it for isolated RSS. No corpus, WordNet database, MiniLM weights, paid API, or real-data model fit was used.

## Measurements

- Dense 12,000 × 384 float32 logistic head: median 0.0409 s per seed (range 0.035–0.051 s); all converged in 3 LBFGS iterations.
- Sparse synthetic TF-IDF/logistic head: median 2.171 s per seed (range 2.120–2.454 s); 50,000 vocabulary entries, 5–7 solver iterations.
- Five fits per head together took 15.87 s child wall including interpreter/import setup. Sequential child maximum RSS was 371,016 KiB across the profile; this `RUSAGE_CHILDREN` high-water mark cannot be attributed to an individual arm.
- spaCy 3.8.0 model initialization took 0.371 s after Python/library imports. Forty warm two-sentence synthetic routes had median 5.329 ms (maximum 8.756 ms).
- Python integer set positive membership path (all 2,000 synthetic queries hit): 10k left entries 0.207 ms; 100k 0.525 ms; 1M 3.880 ms. Reported shallow set-container size excludes integer objects and is not total memory.

## Interpretation and limits

These are synthetic CPU costs, not WHiC measurements. Sparse features are random tokens; dense vectors are random Gaussian values. The preflight excludes MiniLM download/load/tokenization/feature extraction, WordNet installation/index/query, real-data parsing and cache creation, leakage filtering, development selection, evaluation, bootstrap analysis, and unsupported NatLog fallback paths. It does **not** close the total five-seed budget or authorize payload access. H1/H2/H3 remain `NOT_RUN`.

The parser `RUSAGE_CHILDREN` record is cumulative across benchmark children and cannot isolate parser RSS. No energy meter was available; energy was not measured. Three command setup errors before the successful registered run are documented in `failure_notes.txt`; no benchmark result was produced by those probes.

## Reproduction

Use Python 3.12.14 and the pinned versions in `requirements.lock`; set `OMP_NUM_THREADS=5 OPENBLAS_NUM_THREADS=5 MKL_NUM_THREADS=5`, set `PYTHONPATH` to include the repository and isolated spaCy 3.8.0 environment, then run:

```sh
python experiments/natlog_h1/run_synthetic_resource_preflight.py all
python experiments/natlog_h1/run_synthetic_resource_preflight.py parser-worker
python experiments/natlog_h1/verify_synthetic_resource_preflight.py results/natlog_synthetic_resource_preflight_20261210_attempt001/raw_output.json
```

The raw parser-worker stdout is embedded in `raw_output.json`; the first command alone does not emit the combined archive wrapper fields. Hardware/environment details are in `environment.json` and `platform.txt`.
