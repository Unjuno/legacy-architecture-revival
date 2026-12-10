# R34 asynchronous runtime comparison — r1

**H3: `FAIL_NARROW_H3`. Independent audit: `R34_INDEPENDENT_AUDIT_PASS`.** This result rejects the registered 2× complete-path speed target for this project-defined Python asynchronous runtime on this workload and host. It does not reject all SHRUTI mechanisms, does not test H1/H2, and is not historical-failure evidence.

## Question and design

The preregistered question was whether a multi-process, owner-partitioned asynchronous event executor could match a single-process indexed forward-chaining executor and improve the complete input-to-answer path by ≥2× without higher peak memory. The comparison used ten seed clusters, 256 predicates, 256 entities, 1,000/10,000 rules and facts, 4/16-layer balanced DAGs, 2/4 worker counts, plus hub-skew diagnostic conditions. Each of 120 cells produced 512 membership-query answers.

This is a project operationalization motivated by Mani & Shastri (1994), *Massively Parallel Simulation of Structured Connectionist Networks: An Interim Report*, UPenn MS-CIS-94-10, §§5.2–5.4, [official report record](https://repository.upenn.edu/cis_reports/492). The primary report describes random predicate/concept ownership, consequent-predicate rule placement, integer markers, asynchronous active messages and a synchronized fallback. The exact Figure 8 termination code, fallback threshold and message struct were not recovered. R34 therefore does not claim source-faithful SHRUTI or CM-5 replication.

## Results

The balanced-stratum primary metric was fixed in advance: for each seed, average the sequential/parallel complete-path speed ratio equally over its eight size×depth×worker cells, then bootstrap the ten seed clusters 20,000 times.

| Endpoint | Result | Registered condition |
|---|---:|---|
| Equal-cell speed ratio, sequential / asynchronous | 0.06942; 95% CI [0.06784, 0.07101] | Lower bound ≥2.0: **FAIL** |
| Reciprocal interpretation | Parallel path about 14.4× slower under the registered equal-cell summary | — |
| Sampled process-tree RSS ratio, asynchronous / sequential | 0.9409; 95% CI [0.9321, 0.9510] | Upper bound ≤1.0: **PASS** |
| Exact answer and event audit | 122,880 answer rows; 120/120 cells; 60/60 inputs; zero mismatches | **PASS** |

The complete-path means by balanced workload size/depth were:

| Rules and facts | Layers | Sequential mean | Asynchronous mean | Mean cell speed ratio |
|---:|---:|---:|---:|---:|
| 1,000 | 4 | 0.0457 s | 0.2453 s | 0.1887 |
| 1,000 | 16 | 0.0558 s | 0.7401 s | 0.0762 |
| 10,000 | 4 | 0.2120 s | 25.1138 s | 0.00844 |
| 10,000 | 16 | 0.2620 s | 61.3965 s | 0.00436 |

The repeated in-memory query-only lookup was faster for the parallel workers (roughly 18–20 μs per 512-query batch versus 36–46 μs for sequential across these strata). That secondary measurement begins after closure is already built and excludes input, worker startup, propagation and IPC; it does not offset the registered complete-path failure. The data show that distributing these activations through Python processes dominates the measured end-to-end path as the workload grows.

The sampled RSS mean was about 21,158 KiB sequential and 19,406 KiB asynchronous on the 80 balanced cells. This is `/proc` process-tree `VmRSS` sampled at a nominal 5 ms polling target and may miss short peaks. No energy measurement was made.

## Audit and reproducibility

The independent verifier regenerates all 60 inputs; recomputes the least fixed point with a separately coded agenda oracle; simulates owner routing and event counters independently; checks per-owner closure hashes, all 512 answers per method/cell, timings, RSS records, and SHA-256 manifests. It reports `R34_INDEPENDENT_AUDIT_PASS` with no failures. The method outputs contain exact answer vectors and closure digests/counts; the independently regenerated facts validate the complete closures without adding a closure transfer to the timed serving path.

Reproduce from frozen runner commit `94376f8f0aee712fe67fbc2787dddbfe5c7a2501`:

```bash
python experiments/shruti_cm5/async_runtime.py \
  --run results/shruti_async_runtime_20261205_r1 \
  94376f8f0aee712fe67fbc2787dddbfe5c7a2501
python scripts/verify_r34_shruti_async.py results/shruti_async_runtime_20261205_r1
python scripts/analyze_r34_shruti_async.py results/shruti_async_runtime_20261205_r1
```

The environment was Python 3.12.14 on Linux x86-64 / AMD EPYC 9V74; five CPUs were in the process affinity set, with a cgroup CPU quota of four CPUs and a 16 GiB memory limit. No accelerator or external model was used. All 60 JSON theory inputs (6,398,992 bytes), 120 paired outputs, per-method stages, query vectors, operation counts, sampled RSS, environment and hashes are in this immutable archive. The total measured runner wall time was 2,523.37 seconds.

The first analysis output computed the same registered intervals but did not archive the bootstrap draws. It is preserved as `analysis_initial_without_draws.json`. The additive analysis-script correction committed as `2935f82f727884b2f55d36ca8c7caa60285dc284` reran the same formula, seed and thresholds and saved the 20,000 speed and RSS resamples in `analysis.json`. The result is unchanged. `SHA256SUMS` covers the runner-produced inputs/cells/environment/summary; `ANALYSIS_SHA256SUMS` covers the independent audit, both analysis outputs, final status, and this report.

## Scope and next work

This H3 failure is for this Python multiprocessing implementation, generated unary-Horn distribution, five-CPU-affinity/four-CPU-quota host, and the registered complete-path measurement. It does not establish a universal disadvantage for connectionist parallel inference, nor explain why the historical work did or did not spread. The 1994 report documents a positive specialized-hardware SHRUTI-CM5 software demonstration; this result is not evidence that representation learning would have changed that outcome.

Next: keep R34 closed to tuning and continue the overall research goal with a distinct historical mechanism or a fresh rights-cleared task that supports separate H1 representation, H2 attention-free transfer, and H3 lightweight-baseline comparisons. Overall research status remains **ACTIVE**.
