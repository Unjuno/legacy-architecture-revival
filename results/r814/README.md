# R814–816 | A finite limit on routing gains

For R810-style synthetic Boolean queries, keep cost interpolation with the filtered reverse branch. Size-specific tables did little beyond pooling at these sizes. Direct generation did not justify replacing interpolation. The next useful change is to reduce work inside an executor or provide a genuinely informative new input.

## Comparisons

Replayed R813 from its raw records with byte-identical summary. Use [R811](../r811/README.md) timings at 32 and 96 nodes for three cold methods. Apply one measured R813 filtered/full mean multiplier to the original reverse timings at both endpoints. This approximation can miss size-dependent index costs. Pooling averages corrected costs, scaling interpolates by vertex count. Each chooses the minimum cost per slot. All methods execute the same selected forward, indexed forward or filtered reverse branches. R814 also includes the frozen R810 interpolation table (different training data).

Mean µs per workload | Selected | Indexed forward | Filtered reverse | Frozen | Pooled | Scaled | Assisted | Direct
---|---:|---:|---:|---:|---:|---:|---:|---:
[R814](summary.json) |190.56|206.80|163.27|146.61|146.38|146.00|—|—
[R815](../r815/summary.json) |191.76|209.23|159.80|—|142.63|141.91|144.28|142.38

* [R814 protocol](../../research/R814.md) 861f0195. **FAIL** for 5% savings by scaling vs best competing mean. Ratio 0.9974 (paired 95% interval 0.9924–1.0052). Scaling changed only 3 of 64 slots vs pooling, all at 48 nodes. At common fixed-arm costs two improved and one worsened. The three differences nearly canceled, yielding projected means 141.804 vs 141.795 µs.
* [R815 protocol](../../research/R815.md) ba99b380. **FAIL** for direct saving 5%. Ratio 1.0033 (0.9957–1.0130). All four builders had identical cost data. The direct and scaled tables differed on 2 slots (64 workloads). Fixed-arm substitution slightly favored direct at 138.27 vs 138.67 µs. The observed full means reversed this small ordering. Timing noise and dispatch costs prevent attributing the reversal to a particular operation.

R815 uses 16 training specifications and 16 held-out specifications. Assisted predicts costs normalized by training grand mean. Direct predicts winner indicators. Each averages scores from three registered random tanh maps with ridge readouts before emitting four categorical actions. [Construction data](../r815/construction.json) include float64 residual checks. Median of five builds in µs for pooled, scaled, assisted and direct was 171, 87, 820 and 342 plus shared reading and aggregation (29026 µs) and joint validation (25 µs). These short timings are descriptive, measured in fixed order. The relevant historical timed calls took 6.892 s in R811 and 2.677 s in R813, shared across builders. These sums exclude fixture creation, checks and maintenance. Preexisting measurements need not be collected again. No measured inference saving for direct over scaling to repay added construction.

## R816 · What could a better generator change?

[Plan](../../research/R816.md) 059d995e after R814, [diagnostic](../r816/summary.json) on the R815 matrix. Each slot fixes size, degree, origin count, hub count and probe count. It has 32 observations (16 seeds by two target groups). For any deterministic table over these slots, sum the fixed-arm median times of its chosen action across observations. In each slot this sum is at least the smallest of three action sums. Choosing each minimizer attains equality. Thus on this finite matrix the lowest projected mean is **136.30 µs**, just **1.98%** below pooled (139.06 µs). This optimistic diagnostic omits dispatch and uses test outcomes. It cannot bound new inputs, different executors, implementation changes, or population performance.

Choosing the empirical winners from R814 instead gave 136.92 µs projected on R815. **FAIL** for 5% saving vs pooled, ratio 0.9846 (0.9669–1.0036). This diagnostic has extra supervision costing 6.684 s of R814 fixed-arm timed regions. It was never used for R815 fitting. Independent reconstruction checked all slot costs and replayed 8192 table executions with the prediction function blocked, observing zero generator calls.

## Reproduce

Use CPython 3.12.14 with requirements.txt scientific packages, AMD EPYC 9V74 CPU 2, uncontrolled clock and host load. Integer traversal, one workload per call, GC off during timing. Cold times include feature extraction, dispatch, acquisition, index construction and Boolean output on supplied graphs. No semantic teacher, peak RAM or energy measurement. Full H1/H2/H3 remain NOT_RUN here. Interpretation is limited to dispatch over the supplied partial FAUSTUS recognizer.

Each study uses 16 independent seed clusters (81401–81416 or 81501–81516), paired 48/80-node label schedules, mean degrees 14/18, 3/6 origins with one hub or one low-degree origin, both target pools and 1/3/6/24 questions. Five interleaved repeats, 2048 workload prefixes per study. Means of medians, paired percentile intervals over 10000 whole-seed draws with comparator minimum recomputed. All timed answers matched stock. Both runs passed independent path-language replay. Raw nanoseconds and decoded policies are saved alongside each summary. Keep earlier timing artifacts fixed. R816 reads published records.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D/a" "$D/b"
taskset -c 2 python scripts/r814.py "$D/a"
python scripts/check_r814.py "$D/a"
taskset -c 2 python scripts/r815.py "$D/b"
python scripts/r815.py "$D/b" --check
python scripts/r816.py "$D/diagnostic.json"
cmp "$D/diagnostic.json" results/r816/summary.json
```
