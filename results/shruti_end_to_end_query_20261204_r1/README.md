# SHRUTI-inspired end-to-end multi-argument query screen — r1

**Correctness: `QUERY_AUDIT_PASS`. Efficiency: `UNCERTAIN_EXPLORATORY`.** The 50 preregistered theory cells generated 5,000 query cases. Two isolated single-process workers returned identical full-capacity answers; the independent exhaustive Cartesian oracle matched all outputs. The verifier checked 30,000 saved answer rows and all hashes with zero failures. In the low-capacity diagnostic, 1,537 lost query cases had every full proof cut by at least one explicitly ignored input-row event.

The marker/phase-bank worker and indexed relational worker tied exactly in full-capacity operation totals: 24,330 index probes, 50,190 bucket-row visits, 50,190 partial extensions, and 1,556 proofs each. For query-batch medians, the mean paired cell ratio (marker / relational) was 0.989, with median cell ratio 1.004 and an exploratory seed-cluster bootstrap 95% interval of 0.970–1.007. That interval crosses 1. For load + build + first query, the ratio was 1.062 (exploratory 95% interval 1.044–1.081), so the marker path was slower. Peak RSS ratios were effectively tied (mean 1.0003; exploratory interval 0.9998–1.0007).

The registered plan called for paired bootstrap intervals but had not specified the resampling unit, estimator, replicate count, or RNG seed. These timing intervals were calculated after the aggregate timings had been inspected; a post-run amendment records the exact method and labels them exploratory. Do not use them as a confirmatory efficiency pass. The experiment therefore finds no reliable runtime, operation-count, or memory advantage for the marker/bank data structure on this workload. It is not evidence against all SHRUTI variants.

The experiment uses five seeds, relation sizes 4–64, sparse and dense generated strata, three-antecedent joins, and a fixed universe of 20 entities. It encodes per-relation row truncation as a capacity stress proxy; it does **not** simulate the source's dynamic-instantiation `k2`, neural synchrony, asynchronous CM-5 messages, or distributed execution. H1 and H2 are not tested; broad H3 and historical causation remain open.

Reproduce the run with:

```sh
python experiments/shruti_cm5/end_to_end_query.py --run results/shruti_end_to_end_query_20261204_r1 01d8e06eb4931f1809ba1ad640a982f6a4100b74
python scripts/verify_shruti_end_to_end_query.py results/shruti_end_to_end_query_20261204_r1
python scripts/analyze_shruti_end_to_end_query.py results/shruti_end_to_end_query_20261204_r1
```

The source-bound input files and raw cell results are listed in `SHA256SUMS`. Environment: Python 3.12.14, Linux x86_64, AMD EPYC 9V74, five logical CPUs allocated to the workspace, standard-library Python, no accelerator. Per-worker peak RSS includes the isolated Python process; process startup is outside measured load/build/query latency.
