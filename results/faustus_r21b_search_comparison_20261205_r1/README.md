# R21b: FAUSTUS marker passing vs. factored BFS search

Status: **PASS_NARROW_OUTPUT_EQUIVALENCE; efficiency depends on the workload weighting.** This is a synthetic path-recognition study of two source-inspired executors. It is not an H1, H2 or H3 result, does not test KODIAK semantics or natural-language extraction, and says nothing causal about why FAUSTUS or marker-passing systems succeeded or failed historically.

## Question and hypothesis

Norvig (1989), §12 (printed pp. 617–618), says marker passing was not crucial to FAUSTUS if another search procedure found equivalent inference types. R21b asks whether the existing combined Figure-8 marker-state executor (M) and a separately implemented Table-2 regular-expression BFS (Q) return the same accepted path-property records and Table-3 suggestions on generated graphs, and how their full Python routes compare.

M propagates marker/concept/nine-state DFA tuples. Q independently interprets the five Table-2 path patterns using per-origin regex-position BFS. Both read the same serialized graph, construct the same adjacency representation, emit accepted `(marker, concept, property)` records and a lossless factored representation of Table-3 suggestions. The exact graph split, seeds and criteria were committed before generating the 60 confirmation inputs (protocol commit `5289876151e016381ae4059dcf91ba684a570cc1`; frozen runner commit `a62a75a5826c97308192931ca8d065a4f55d8ffd`).

## H/T/D/C/U

- **H:** M and Q have exact accepted-record and suggestion equivalence on each of 60 fresh graphs. Latency advantage is empirical.
- **T:** 10 seed clusters, 2 graph sizes (200/800 nodes), 3 background out-degrees (2/8/32), 40 marker origins, 10 alternating paired timings per input. Full timing includes JSON read/parse, graph/adjacency construction, path recognition and canonical factored-output construction. It excludes initial random graph generation. Raw inputs and all measurements are saved here.
- **D:** **Exact output PASS.** The independent verifier independently replays all five Table-2 regular expressions and reconstructs factored Table-3 descriptors; it matches all 60 M and Q accepted-record and descriptor count/hash pairs, with zero errors. Under the preregistered equally weighted graph-level Q/M latency-ratio analysis, the 10-seed-cluster mean is **1.0306** (95% CI **1.0238–1.0376**), which meets the narrow `M_ADVANTAGE` criterion. This corresponds to roughly 3% lower M latency under that equally weighted condition statistic.
- **C:** The result is sharply conditional on graph degree and aggregation. By degree, mean Q/M is 1.223 (95% CI 1.212–1.234) at degree 2, 0.973 (0.961–0.985) at degree 8, and 0.896 (0.888–0.905) at degree 32. Thus M is faster in the sparse graph stratum; Q is faster in the two denser strata. Graph generation, Python representation and the factored-output encoding may drive these differences.
- **U:** Synthetic graphs only; no semantic plausibility, agenda, antipromiscuity, parser/extractor, real text, OOD task or modern neural baseline. No energy or pinned CPU-clock measurement. No claim about historical failure causes. Peak RSS was measured in separate processes that each traversed the entire graph suite, so it is a suite-level peak, not a per-query allocation measurement.

## Timing results and estimand sensitivity

Registered primary summary (equal graph weighting; ratios are paired by input, averaged within each seed, then bootstrapped across 10 seeds with 20,000 resamples and RNG seed `20261205`):

| Statistic | Marker passing M | Search BFS Q |
|---|---:|---:|
| Per-graph full-route median, pooled p50 | 93.78 ms | 89.56 ms |
| Per-graph full-route median, pooled p95 | 2.270 s | 1.972 s |
| Throughput at pooled p50 | 10.66 graphs/s | 11.17 graphs/s |
| Whole-suite peak RSS in separate process | 161,112 KiB | 161,112 KiB |

The primary registered decision uses the mean of the 60 paired per-graph latency ratios, with equal weight for each graph condition. A pre-specified-factor descriptive analysis shows the crossover:

| Base out-degree | Graphs | Mean Q/M (seed-cluster 95% CI) | Direction |
|---:|---:|---:|---|
| 2 | 20 | 1.223 (1.212–1.234) | M faster |
| 8 | 20 | 0.973 (0.961–0.985) | Q faster |
| 32 | 20 | 0.896 (0.888–0.905) | Q faster |

An exploratory alternative weights conditions by their measured compute time: within each seed, sum the per-graph median route times and calculate Q/M. It yields **0.8889** (95% CI **0.8790–0.8996**), so Q takes about 11.1% less cumulative time over this exact 60-graph suite. This is not the registered primary decision and does not replace it; it shows that the aggregate “winner” reverses when dense, expensive graphs contribute proportionally more work. The median per-graph Q/M ratio is 0.965, also different from the registered mean ratio. Accordingly, the aggregate mechanism advantage is workload-weight dependent and must not be generalized beyond these graph distributions.

The result is not a twofold end-to-end gain. Both routes use the same Python runtime and host; comparisons against a modern lightweight neural model were not part of this study. The matching suite-level RSS is consistent with no memory difference at this coarse measurement boundary.

## Factored candidate representation

The lossless descriptor stores concept, compatible property pair, class label and the two sorted marker-ID sets; expanding it gives the full Table-3 pair set, excluding self-collisions. Before this run, an exhaustive mechanics audit compared descriptor expansion against direct explicit pair enumeration for **32,768** combinations of marker subsets across all five properties, plus duplicate-ID idempotence; it passed.

On the 60 measured graphs, descriptors represent a median of **293,007** explicit classed candidate rows and a maximum of **6,141,175** rows. The maximum descriptor count is **4,754**; across conditions the median is **999.5** descriptors. For the smallest registered fixture, the 123 descriptors expanded to exactly 535 explicit rows; 10-repeat medians were 0.140 ms to expand versus 0.442 ms to directly materialize the pairs. This bounded expansion microdiagnostic is descriptive and excluded from primary full-route latency.

## Interpretation

The output-equivalence hypothesis is supported for this finite synthetic workload. The search alternative is not uniformly faster or slower: marker propagation wins under sparse degree-2 graphs, while Q wins under denser degree-8/32 graphs. A score that weights each grid cell equally produces a narrow M advantage, while total workload time favors Q because the dense graphs consume much more time. Neither executor has a general advantage independent of the chosen graph distribution and aggregation. This finding is consistent with Norvig's interchangeability claim but does not establish semantic equivalence on FAUSTUS inference classes beyond accepted path properties and Table-3 candidate generation.

R21 r1 and r2 remain separate: r1 was invalid due to queue explosion; r2 has a nine-case partial correctness audit but no timing decision because explicit candidate-pair generation was too expensive. See their separate archives in `../faustus_r21_search_comparison_20261205_r1/` and `../faustus_r21_search_comparison_20261205_r2/`. They are not pooled with R21b.

## Reproduction

### Retrospective implementation asymmetry found 2026-12-07

A static follow-up audit found that the timed marker implementation carries and copies a path tuple on each recognized transition, although the registered R21b accepted-set and descriptor outputs immediately discard path provenance. The BFS implementation does not create paths. This does not change archived timings or output-equivalence results, but it limits attribution of the measured runtime crossover to the two search mechanisms themselves. The amount this asymmetry contributes is unknown. A follow-up path-symmetric comparison is preregistered in [R21c](../../research/R21C_PROVENANCE_SYMMETRY_PLAN.md); the source audit is [here](../../research/R21B_PROVENANCE_COST_AUDIT_20261207.md).

From repository root:

```bash
python scripts/audit_faustus_r21b_descriptors.py
python experiments/faustus_r21b/run.py run --out results/faustus_r21b_search_comparison_reproduction
python scripts/verify_faustus_r21b.py results/faustus_r21b_search_comparison_reproduction
python scripts/analyze_faustus_r21b.py results/faustus_r21b_search_comparison_reproduction
```

The registered run took about ten minutes on the environment below. Inputs, per-instance raw timings/operations, output counts and hashes, verification, RSS runs, analysis, code hash, and file SHA-256s are stored alongside this report.

## Environment and limitations

- AMD EPYC 9V74 (KVM guest), 5 CPUs visible, single-threaded sequential Python execution.
- Python 3.12.14; Linux `6.18.64-x86_64`, glibc 2.41; standard-library execution.
- Clock was not pinned; the environment exposes no governor value. Both methods ran on the same host, alternated within each timing pair; filesystem input pages could be cached across repetitions.
- No GPU, external API, power meter, or neural baseline was used.

## Files

- `inputs/`, `inputs_manifest.json`: all 60 serialized synthetic graphs and hashes.
- `metrics.json`: per-graph paired timings, operation counts, exact output counts/hashes and inputs.
- `verification.json`: independent full-run audit.
- `analysis.json`: primary summary, stratified results and workload-weighting sensitivity.
- `downstream_expansion.json`: bounded explicit-vs-factored output diagnostic.
- `rss.json`, `manifest.json`, `sha256sums.txt`: resource readings, environment/code provenance and checksums.
