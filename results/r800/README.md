# R800–801 | Direction and index costs

Replayed R799 from raw rows with byte-identical summary. Followed Norvig's Figure 8 and Tables 2–3 via [marker_states](../../experiments/faustus_minimal/marker_states.py). These optional executors return Boolean proposal membership only. They consume the R595 demonstration and graph directly. No model inference, text understanding, witness construction or agenda processing.

[Reverse](../../experiments/faustus_minimal/reverse_queries.py) walks incoming edges from a queried accepting state. It keeps the original relation and inverse flag on each edge, traces all possible predecessor states, and stops each search after finding two distinct marker identities. This suffices since at least one differs from any nonempty partner. With just one identity the exact bit is required. An empty first partner short-circuits the second. The supplied DFA has no transitions into START. [Forward](../../experiments/faustus_minimal/indexed_forward.py) groups outgoing edges by the same fields and propagates complete marker sets over the selected subgraph.

## R800 · Index construction included

[Protocol](../../research/R800.md) 0ffcc396. Mean µs per graph workload.

Questions | Combined | Selected | Reverse including build | Reverse supplied | Index alone
---|---:|---:|---:|---:|---:
1|242.4|139.0|88.1|29.9|46.6
3|248.1|198.6|99.2|42.9|46.5
6|248.9|250.1|118.2|60.6|46.4
24|257.0|257.5|218.4|160.9|46.8

**PASS** at one vs the faster aggregate forward control. Ratio 0.634 (95% interval 0.570–0.705). Degree 8 reversed this ranking in both origin counts. With two origins reverse took 51.2 vs 32.1 selected. At degree 24 with eight origins it took 121.8 vs 336.4. Index alone excludes releasing the returned index. Use measured complete calls for comparisons.

## R801 · Comparable incoming and outgoing buckets

[Protocol](../../research/R801.md) 0ffcc396. Fresh seeds. Mean µs including acquisition and plan construction even for supplied indexes.

Questions | Unindexed selected | Supplied reverse | Supplied forward | Build + reverse | Build + forward
---|---:|---:|---:|---:|---:
1|146.9|30.2|61.8|88.4|121.5
3|207.2|47.4|85.9|108.2|149.2
6|277.0|66.7|115.4|126.7|175.2
24|289.2|176.9|124.5|240.9|188.9

**PASS** at one supplied probe, ratio 0.489 (0.460–0.517). At 24 probes the ratio reversed to 1.421 (1.363–1.481). Forward reuses propagated sets across targets. Reverse may repeat reachability work per target. At degree 24 and two origins, 24 supplied reverse probes took 380 vs 138 µs. With eight origins they took 226 vs 272 µs. More origins can enable earlier termination. Direction alone is not isolated.

## Reproduction and limitations

Use requirements.txt scientific packages, CPython 3.12.14, CPU 2 on AMD EPYC 9V74, uncontrolled frequency, integer masks, one graph per call. GC disabled during calls. Each run uses 16 independent seed clusters of 16 nested synthetic cases under [R798](../r798/README.md). Means of five-repeat workload medians, paired 10000-draw percentile bootstrap over seeds. [R800](summary.json) arm ratios use selected as denominator, cold_best uses the faster forward mean per draw. [R801](../r801/summary.json) ratios use supplied forward. Summary ranges and raw nanoseconds accompany each run. All timed predictions matched stock, all replays matched independent path languages. The extra test covers empty graphs, repeated and colocated markers and all target-label pairs on its fixtures.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python scripts/test_boolean_queries.py
D=$(mktemp -d)
for i in 800 801; do
  mkdir "$D/$i"
  taskset -c 2 python scripts/r$i.py "$D/$i"
  python scripts/r$i.py "$D/$i" --check
done
```

No index update costs, peak memory, natural data or neural comparisons. H1/H2/H3 NOT_RUN here. For a fresh graph, test a fixed selector using degree and query count on independent intermediate densities before recommending deployment. Compare against the best fixed cold arm, including dispatch overhead.
