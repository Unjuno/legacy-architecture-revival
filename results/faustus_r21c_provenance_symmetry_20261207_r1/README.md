# R21c: symmetric path-provenance comparison

Status: **PASS_NARROW_OUTPUT_EQUIVALENCE; PATH-FREE M0 FASTER ON THIS SYNTHETIC GRID; NO H1/H2/H3 RESULT.** Full run completed 2026-12-07.

## Question and protocol

R21b's marker implementation retained and copied path tuples even though its registered accepted-set output discarded them. The BFS implementation retained no paths. R21c compared path-free combined-DFA marker passing (M0) with the independent path-free Table-2 regex BFS (Q0), with the original path-retaining marker (Mpath) as a secondary provenance-cost diagnostic. The protocol was committed as `5c00277` before R21c runner code and fixture/full-input generation. The runner/verifier were committed as `2f67fe2` before the full run.

The study used 60 fresh generated graphs: ten seed clusters `(2101, 2203, 2309, 2411, 2503, 2609, 2711, 2801, 2903, 3001)`, 200/800 nodes, background out-degrees 2/8/32, and 40 marker origins. The primary route timing included input-file read, JSON parse, graph deserialization/indexing, recognition, accepted-record projection and factored descriptor construction. M0 and Q0 had ten alternating paired full-route repetitions per graph. Mpath had ten secondary repetitions per graph.

## H / T / D / C / U

- **H:** M0 and Q0 produce identical accepted records and lossless factored descriptors on all fresh graphs. Removing unused provenance from M changes latency relative to Mpath; no direction was assumed.
- **T:** As above; all 60 raw graphs and per-instance metrics are archived.
- **D:** Output parity required independent regex replay for all 60 inputs and exact accepted/descriptor count/hash agreement for M0, Mpath and Q0. The independent verifier reports **PASS, 60/60, zero errors**. Primary latency is paired per-graph median Q0/M0 averaged within the ten seed clusters and bootstrapped across seeds with 20,000 draws, RNG seed 20261207. Secondary path cost is Mpath/M0 under the same aggregation.
- **C:** M0 is a project implementation of a combined DFA; Q0 separately evaluates each Table-2 regex. Equal outputs do not equalize all executor structures. Python object costs, graph distribution and host affect results. Mpath's absolute route includes work needed for proof paths in applications that consume them.
- **U:** Generated path graphs only; no KODIAK knowledge, semantic agenda, natural-language extraction, learned representation, neural comparator, OOD task, energy measure, or historical-cause inference.

## Results

| Decision/statistic | Estimate | Seed-cluster 95% CI | Interpretation |
|---|---:|---:|---|
| Primary Q0/M0 full-route ratio | 1.1383 | 1.1278–1.1477 | M0 is about 12% faster than Q0 for the registered synthetic workload; not a 2× gain |
| Secondary Mpath/M0 ratio | 1.1022 | 1.0938–1.1106 | Mpath takes about 10% longer than M0 overall |

The exact output hypothesis passes. The latency decision favors path-free M0 under the registered aggregate. It is an executor-level, synthetic, host-specific result. It is not evidence for H1/H2/H3, a general abstract marker-passing advantage, or an explanation of historical performance.

An explicitly **exploratory, post-hoc** degree-stratified summary is saved separately:

| Background degree | Q0/M0 (95% CI) | Mpath/M0 (95% CI) | Q0/Mpath (95% CI) |
|---:|---:|---:|---:|
| 2 | 1.241 (1.223–1.260) | 1.004 (0.990–1.019) | 1.237 (1.214–1.257) |
| 8 | 1.072 (1.043–1.098) | 1.091 (1.065–1.116) | 0.984 (0.962–1.006) |
| 32 | 1.102 (1.090–1.114) | 1.212 (1.196–1.230) | 0.911 (0.902–0.921) |

The direct post-hoc Q0/Mpath ratio at degree 32 matches the direction of R21b's dense-stratum crossover, while Q0/M0 favors M0. This is evidence that path-retention overhead contributes to the crossover in these implementations. It does not show that provenance alone explains all R21b timing differences or establish an abstract architecture advantage. These subgroup estimates were not registered as separate decision criteria and must not replace the primary decision.

## Environment and limitations

- AMD EPYC 9V74 host advertised through KVM; 5 CPUs visible/available, run sequential and single-process.
- Python 3.12.14; Linux 6.18.64 x86_64; glibc 2.41.
- CPU clock was not pinned; governor was not available. No peak-RSS or energy comparison was made in R21c.
- All execution commands use the Python standard library and repository code; no network, paid service, GPU, or external model was used.

## Reproduction and files

From repository root:

```bash
python experiments/faustus_r21c/run.py run --out results/faustus_r21c_reproduction
python scripts/verify_faustus_r21c.py results/faustus_r21c_reproduction
python scripts/analyze_faustus_r21c.py results/faustus_r21c_reproduction
```

The analysis script's result-directory argument is optional and defaults to this archive. The runner independently writes `summary.json`; the verifier writes `verification.json`.

- `inputs/`, `inputs_manifest.json`: all 60 graph inputs and hashes.
- `metrics.json`: per-graph counts, output hashes, components and raw repetition times for M0/Mpath/Q0.
- `summary.json`: registered overall estimates.
- `verification.json`: independent full-run correctness audit.
- `exploratory_degree.json`: post-hoc stratified analysis.
- `manifest.json`, `environment.json`, `sha256sums.txt`: code/environment/protocol metadata and archive integrity (the checksum file excludes itself).
- `exploratory_degree.json`: explicitly post-hoc degree-stratified ratios with seed-cluster intervals.
