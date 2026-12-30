# R804–806 | Where origin information helps and where it breaks

Keep the R803 hand selector as the portable baseline for these Boolean FAUSTUS controls. A single extra table key helped on homogeneous start groups. Choosing a traversal solely from the first marker proved sensitive to an irrelevant permutation. These experiments test cold execution of the same R595 mapping and supplied graph. No generator, teacher or learned semantic representation was evaluated. H1/H2/H3 and heterogeneous synthesis remain NOT_RUN here.

## Transfer

[R804 plan](../../research/R804.md) 532eb158, [summary](summary.json). Replayed R803 exactly. Half of each of 24 nodes' outgoing edges were moved to eight hubs. Degrees became 7 and 35 or 9 and 45 while mean degree stayed 14 or 18. The multiset of relation, inverse flag and destination triples stayed fixed. This changes sources and potentially truth values. We re-evaluated truth on each new graph. Distinct starts and targets were sampled independently by outgoing degree group. Hubs were not defined by incoming edges.

Mean µs | Selected forward | Indexed reverse | Indexed forward | Frozen table | Frozen hand
---|---:|---:|---:|---:|---:
Low starts, low targets |83.0|115.1|109.0|83.2|95.2
Low starts, hub targets |79.9|103.9|108.1|82.1|90.4
Hub starts, low targets |198.6|116.2|156.7|125.3|106.6
Hub starts, hub targets |202.6|108.3|155.7|125.4|105.5
Overall |141.0|110.9|132.4|104.0|99.4

**PASS** hand / best other aggregate 0.956 (95% interval 0.921–0.992), inside the 1.05 ceiling. Changing the origin pool had a larger descriptive effect on forward work than changing the target pool. No causal attribution to degree alone across different nodes.

## Same timing data, one extra feature

[R805 plan](../../research/R805.md) e8213928, [summary](../r805/summary.json). The three fixed means were 134.18, 98.89 and 125.87 µs in the same order. Frozen hand took 90.82. R804 minimum mean lookup by degree, origin count and prefix took 90.16. Splitting each cell by whether the first origin has more than 16 outgoing edges took 83.86. It changed 256 of 1024 decisions. Secondary split/pooled ratio 0.930 (0.901–0.960). This reuses identical historical measurements and includes feature reads. Fixed candidate timed regions totaled 2.469 s in R804, excluding fixture construction and verification. Joint table fitting including file reads took median 12.27 ms (9.00–13.08) over five runs. These are shared costs. No separate incremental fitting or maintenance estimate.

**UNCERTAIN** for the primary single-bit rule alone, 92.23 µs / best competitor 83.86 µs, ratio 1.100 (1.036–1.162) crossing 1.05. The bit perfectly identifies a homogeneous origin pool by construction.

## Same markers, different insertion order

[R806 plan](../../research/R806.md) d500d6c7, [summary](../r806/summary.json). Half the starts came from each group. Each pair preserves marker IDs, locations, targets, queries and graph. Only insertion order changes. The single rule chooses selected forward for low first, indexed reverse for hub first.

Mean µs | Low first | Hub first
---|---:|---:
Selected forward |156.33|155.92
Indexed reverse |110.56|107.00
Indexed forward |142.05|140.83
Frozen hand |106.18|104.21
Sum of origin degrees >64 selects reverse |107.46|104.70
Single origin |155.80|108.70

**FAIL** single slower/faster mean ratio 1.433 (1.246–1.644). Fixed modes changed at most 3.4% in point estimates. This implicates dispatch. It does not isolate every traversal order effect. The symmetric ratio is bounded below by one, so its percentile interval is unsuitable for testing equality near one. The sum threshold duplicates an origin count switch here. R805's split table was not timed in R806. Next compare permutation-invariant features and a count-only control with varying hub fractions at fixed count before compiling learned dispatch.

## Reproduction

Use the scientific packages in requirements.txt, CPython 3.12.14, AMD EPYC 9V74 CPU 2, uncontrolled frequency and host load. Integer propagation, one graph per call, GC off during timing. Measure acquisition, feature extraction when applicable, index construction and Boolean output. No graph creation, peak memory or energy comparison. Seed ranges 80401–80416, 80501–80516 and 80601–80616. One graph per seed and density, two or eight origins, shuffled R798 prefixes of 1, 3, 6 and 24 questions. Each panel has 1024 workload prefixes from 16 independent clusters. Five interleaved timings per method, aggregate means of workload medians, 10000 paired seed percentile resamples. R804 and R805 recompute best competitor per draw. All timed answers matched stock and replays matched independent collision languages. Raw ns in runs.jsonl, policy.json contains fit timings and entries (empty setup for R806). Keep published historical inputs when replaying.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python scripts/test_dispatch_shift.py
D=$(mktemp -d)
for i in 804 805 806; do
  mkdir "$D/$i"
  taskset -c 2 python scripts/r$i.py "$D/$i"
  if [ "$i" = 804 ]; then
    python scripts/check_r804.py "$D/$i"
  else
    python scripts/r$i.py "$D/$i" --check
  fi
done
```

Audit note. Initial conservation test compared later seeds to the first fixture and failed. Keying originals by seed and degree fixed the test. All 16 R804 seeds passed without changing the workload or timings. Permutation tests also verified constant hand and sum choices and reversed single choices.
