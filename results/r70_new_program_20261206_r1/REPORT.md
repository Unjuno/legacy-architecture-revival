# R70 confirmation report: fresh-program marker transfer and lightweight baseline

Date: 2026-12-06  
Status: **H2 PASS and H3 PASS at Q=128 and Q=256 (all preregistered program×seed cells)**  
Scope: three newly generated synthetic, nonrecursive, one-step relation-composition programs; 600 confirmation graph clusters per program and query density; seeds 41, 53 and 67. This is a narrow structured reasoning result. It does not establish language-to-structure extraction, historical failure causes, or general architecture superiority.

## Questions and frozen decisions

- **H2:** Can a fitted query-marked R-GCN teacher's behavior be compiled to a marker-passing rule table while retaining answer quality and improving complete-path execution cost?
- **H3:** Does that marker-passing executor outperform a directly fitted 20→64→64→1 path-feature MLP on this task?
- The gates were fixed before confirmation scoring: accuracy ≥95%; marker retention ≤1 percentage point by paired graph-cluster bootstrap (upper bound); 95% speed-ratio CI lower bound ≥2×; marker artifact bytes and isolated-worker peak RSS no greater than the comparator. H2 and H3 are independent; no outcome is inferred from the other.
- The D teacher is the fitted R-GCN with supplied structured graph/query inputs. This cycle does not count offline teacher fitting/extraction as serving cost, but those offline costs are retained in the development archive. Serving measurements include JSON input parsing, graph/query conversion and route execution; checkpoint/table load is reported separately. The R70 task has no language encoder or attention at serving time.

## Results

| Query density | H2 family | H3 family | Accuracy range across all routes/cells | 95% speed-CI lower bound, marker vs teacher | 95% speed-CI lower bound, marker vs MLP | Isolated RSS (marker / teacher / MLP) |
|---:|---|---|---|---:|---:|---|
| 128 | PASS (9/9) | PASS (9/9) | 99.911–100% | 43.33–46.88× | 2.88–3.18× | 30,592 / 232,200–233,484 / 205,776–206,720 KiB |
| 256 | PASS (9/9) | PASS (9/9) | 99.921–100% | 69.37–75.05× | 4.07–4.23× | 43,904 / 252,012–257,000 / 206,032–206,856 KiB |

At Q=128, all marker and MLP seed cells are 100%; teacher cells are 99.911–99.974%. At Q=256, all marker and MLP cells are 100%; teachers are 99.921–99.970%. Per-seed paired cluster-bootstrap intervals, metrics, raw per-query predictions, timing samples, route memory runs, and adjudications are retained under `confirmation_evaluation/program_*`. Independent replay and bootstrap audit report PASS with zero errors for all six cells. The family reports require all nine program×model-seed cells per Q and pass independently for both H2 and H3.

Median complete-path latency per request, over all program/seed cells, is 0.320–0.356 ms for marker, 1.026–1.087 ms for MLP and 14.814–16.258 ms for teacher at Q=128; at Q=256 it is 0.455–0.467 ms, 1.876–1.912 ms and 31.989–34.232 ms, respectively. The marker table is 498 bytes; per-seed MLP and teacher checkpoint sizes are recorded in the metrics files. Artifact-size gates pass in all cells. Energy was not measured. CPU frequency/governor was unavailable.

Hardware/backend: AMD EPYC 9V74 host, 5 visible CPU cores; Linux CPU; Python 3.12.14, NumPy 2.3.5, PyTorch 2.6.0+cpu, FP32, one thread. CPU affinity and runtime settings are stored in `environment.json`. All route comparisons share one backend and serialized input per condition. The speed ratios are implementation- and host-specific, not backend-neutral architecture constants.

## Interpretation and limits

This confirmation generalizes the R69 marker-vs-MLP result to three fresh program seeds on the same synthetic one-step task. It supports H2 and H3 for the tested workload and query densities. The runtime table exactly represents a small finite relation-composition rule set. Consequently, the outcome is evidence for the value of a compact compiled executor when the task is structured and rules are recoverable; it is not proof that historical FAUSTUS/marker systems failed primarily due to weak representation construction. The experiment does not test natural text, open-domain knowledge, recursive or long-horizon inference, OOD relation schemas, dynamic updates, or costs of obtaining a production-quality semantic graph.

The experiment uses one software backend and one CPU host; timing may change under optimized native/vectorized kernels and was not compared across hardware. Offline fit, rule extraction, and table-generation costs are not amortized to a deployment break-even workload here. The Q=128 H3 speed margin is the narrowest at 2.88× lower CI, still above the preregistered 2× gate. The invalid duplicate-input family aggregate and its correction are retained; corrected family reports use three per-program files, each containing the three model seeds.

R70 does not close the overall research goal. Next research should test a harder, source-grounded semantic-inference task with complete structure-construction cost in the runtime path, distinguish one-step finite rule compilation from general reasoning, and compare against a competent small neural baseline. Continue FAUSTUS-style semantics only after primary-source and task-provenance review. Keep H1, H2 and H3 separate and retain negative outcomes.

## Reproduction and artifacts

Follow [the execution guide](../../research/R70_EXECUTION.md) and the frozen [preregistration](../../research/R70_NEW_PROGRAM_QUERY_DENSITY_H2_H3_PREREGISTRATION.md). Verify code hashes with `python scripts/verify_r70_source.py --manifest research/R70_SOURCE_SHA256SUMS.txt`. Confirmation inputs were audited and committed before the first score. Each confirmation split was scored once. Run bootstrap, replay, nine route×seed memory workers, corrected per-program adjudication and per-Q family adjudication exactly as documented. Raw data, predictions, timing arrays, hashes, configs, failed invocation record, and reports are in this directory.
