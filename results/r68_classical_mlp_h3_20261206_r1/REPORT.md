# R68 confirmatory report: marker passing versus MLP

## Adjudication

**H3 FAIL under the preregistered family criterion.** All three program families and all nine model-seed cells retained 100% accuracy for both the extracted marker table and the small MLP, and the student table used less artifact storage and peak RSS. However, marker throughput was only 1.235–1.289× the MLP route, below the frozen 2× speed requirement in every cell. No criterion was changed after scoring. The overall research goal remains ACTIVE.

## Hypothesis and registered comparison

R68 tested whether the R67-frozen one-step marker-passing executor could match a competent small MLP at ≥2× complete-path throughput, no larger inference artifact, and no greater isolated peak RSS. Three fresh balanced nonrecursive programs (6713, 6733, 6761), three model seeds each, and a fresh confirmation set were used. The MLP has 5,569 parameters and maps 20 features (16 directed two-edge-path flags plus four queried-relation bits) through a 64–64 ReLU MLP. The marker rule tables were compiled from teacher probes; no oracle table was used at runtime. MLP and teacher models were fit on train rows only.

## Results

Both marker and MLP scored 100% on all 38,400 queries per program/seed (345,600 predictions per route across nine cells). Paired cluster-bootstrap CIs for MLP-minus-marker were exactly [0, 0] pp. Teacher accuracy was 99.8802–99.9922%, included as a reference and not used as the H3 baseline.

| Measure | R68 result | Frozen requirement | Status |
|---|---:|---:|---|
| Accuracy, marker and MLP | 100% in all 9 cells | each ≥95%; marker within 1 pp | PASS |
| Paired MLP-minus-marker 95% CI | [0, 0] pp in all cells | upper endpoint ≤1 pp | PASS |
| Marker / MLP full-path throughput | 1.235–1.289× (mean 1.257×) | ≥2× | **FAIL** |
| Deployed artifact size | 498 B / 24,998 B (table / MLP) | marker ≤ MLP | PASS |
| Isolated peak RSS | 47,488–47,616 / 206,328–206,720 KiB | marker ≤ MLP | PASS |
| Data, extraction, replay, memory audits | all PASS, 0 errors | PASS | PASS |
| Energy | not measured | report if available | NOT_MEASURED |

The ratios use complete one-cluster request timings at batch size one and include JSON deserialization, query/graph materialization, route computation, and answer materialization. For MLP, this includes per-query two-edge-path feature generation and model invocation; for marker passing, this includes edge indexing, one-step closure, and answering all queries. Artifact loading was separately timed. RSS workers included artifact load and processed the full 4,800-cluster/38,400-query confirmation split; the marker worker imported neither Torch nor NumPy.

## Interpretation

The preregistered MLP used relation-path features, so it efficiently evaluates each requested pair without constructing closure for every possible derived pair. Marker passing computes one-step closure once per cluster, then answers the batch of eight queries. On this workload, that tradeoff yielded only a modest 24–29% throughput gain. The classical mechanism has a pronounced storage/RSS advantage but did not meet the project’s 2× end-to-end speed target against this small, adequate learned model. This is a genuine negative H3 result for this exact mechanism, implementation, graph size, and query density; it does not establish an MLP-wide or marker-passing-wide limit.

R68 uses generated graphs with four base and four derived relations, one nonrecursive inference step, and eight queries per graph. The comparison ran on one CPU host (AMD EPYC 9V74, five visible CPUs, Python 3.12.14, Torch 2.6.0+cpu, FP32). Clock/governor were unavailable. The query-feature construction is a meaningful part of the MLP path; its runtime is not delegated to an unmeasured encoder. A new query-count scaling study should determine whether marker closure amortizes when many queries share each graph. This remains an H3 follow-up, not a reinterpretation of R68.

## Reproduction and audit trail

- Frozen protocol and source hashes: [R68 preregistration](../../research/R68_CLASSICAL_VS_MLP_H3_PREREGISTRATION.md), [source manifest](../../research/R68_SOURCE_SHA256SUMS.txt).
- Audited training and confirmation splits: `data/`, `confirmation/data/`, and their SHA256 manifests.
- Full per-seed route metrics and raw predictions: `confirmation/evaluation/program_{6713,6733,6761}/`.
- Independent replay and paired bootstrap: `outcome_audit.json` and `bootstrap.json` in each program directory.
- Route-specific workers and audit: `confirmation/memory/`.
- Per-program and family adjudication: `confirmation/evaluation/program_*/adjudication.json`, `confirmation/family_adjudication.json`.
- Initial measurement command setup failure is preserved at `confirmation/memory_attempt_001/`; no workers ran during that attempt.
