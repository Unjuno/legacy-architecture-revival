# R802–803 | Is learning a direction worth the calibration?

For cold Boolean proposal membership on these synthetic graphs, use the revised hand rule when simplicity matters. Calibration helped against interpolation from two densities but did not establish a practical gain over the rule. Both rules were informed by historical measurements. Neither is a free development baseline.

## Results

Mean microseconds per graph and query prefix, including dispatch, acquisition, temporary index construction where applicable and Boolean output. All arms matched stock and independent path-language checks throughout. R801 summary replayed byte-for-byte before the study.

Study | Selected forward | Indexed reverse | Indexed forward | Hand | Endpoint table | Local table
---|---:|---:|---:|---:|---:|---:
[R802](summary.json) |140.68|119.63|132.39|112.59|106.88|—
[R803](../r803/summary.json) |162.09|128.38|143.46|111.99|118.30|110.32

* [R802](../../research/R802.md) at 52e6b506 **FAIL**. Learned / best comparator 0.949 (95% interval 0.917–0.986), short of 10% savings. Interpolating R801 mean times separately for each origin and query count changed 896 of 1536 decisions versus a degree switch. Learned was faster on 715 and slower on 821 timings, counting even cases where decisions matched. Mean savings were concentrated. At degree 16 and six queries, routing cost rose from 88 to 111 µs with two origins but fell from 205 to 108 µs with eight.
* [R803](../../research/R803.md) at e895f437 **FAIL** on a separate 5% screen. Ratio 0.985 (0.955–1.025), compatible with slower execution. The revised rule uses selected forward for two origins below degree 18 or eight origins at most degree 12. Otherwise use indexed reverse except indexed forward for two origins at 24 queries. Local interpolation changed 320 of 1024 choices versus this rule. R802 became calibration data only for R803. At evaluation degrees 14 and 18 the local table uses R802 neighbors exclusively. The endpoint comparator uses R801. No attribution to extra examples alone since the density coverage changed.

Retrospective minima across three fixed arm medians averaged 89.13 and 97.66 µs. They include timing noise and use unavailable per-case outcomes. No runtime oracle. The two panels have different inputs and rules.

## Cost and scope

R801 fixed candidate calls totaled 3.194 s and R802 added 3.567 s to collect intermediate anchors. Those are sums of timed regions only, excluding fixture preparation, validation, human effort and other arms. Parsing and compiling tables took median 11.22 ms (9.56–22.34) for endpoints and 30.67 ms (26.12–87.46) for both tables together across five fits. For illustration, at 10000 R803 calls the mean implies 1.103 s local execution plus 0.031 s joint fitting if archived data are available, versus 1.120 s hand execution. Collecting both anchor sets afresh adds at least 6.76 s if charged in full. Shared historical measurements should be counted once. No reliable break-even against the hand rule given the interval.

This is empirical cost prediction compiled to discrete lookup, not a neural generator. No model calls in execution. H12 across heterogeneous systems and H1/H2/H3 remain NOT_RUN here. No peak RAM, index reuse, semantic teacher or natural graph evidence. Next test whether irregular graph structure invalidates mean-degree dispatch before investing in a learned generator.

## Replay

CPython 3.12.14, requirements.txt scientific packages, AMD EPYC 9V74 CPU 2, uncontrolled frequency/load, integer marker operations, one workload per call. R798 generator with four tapes per seed, 32 nodes, nested degrees 12/16/20 then 14/18, two or eight origins, prefixes 1/3/6/24. Seeds 80201–80216 then 80301–80316. Five shuffled repeats with GC disabled during each call. Workload medians averaged equally. Percentile intervals use 10000 paired whole-seed resamples with comparator minimum recomputed. Only 16 clusters per panel. Raw nanoseconds in runs.jsonl and choices in policy.json. Use repository root and retain published historical timing inputs for fitting.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
for i in 802 803; do
  mkdir "$D/$i"
  taskset -c 2 python scripts/r$i.py "$D/$i"
  python scripts/check_r$i.py "$D/$i"
done
```

To audit without retiming, replace the taskset line with a copy of runs.jsonl and policy.json from each corresponding result directory. R802 replay remained byte-identical after sharing the checker with R803.
