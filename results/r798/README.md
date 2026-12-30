# R798–799 | Boolean questions over shared marker paths

R797 statistics replayed identically. The new optional [executor](../../experiments/faustus_minimal/boolean_queries.py) answers whether a given target has a given Table 3 suggestion class. It restricts the supplied transitions by backward reachability, then propagates sets of marker identities as integer masks until stable. Two nonempty masks support a collision iff their union contains at least two identities. This handles even distinct markers at one concept. No witnesses, proposal multiplicities or ranking are returned. The mapping assumes one accepting state per shape in this grammar.

## R798 · Fresh setup

[Protocol](../../research/R798.md) at 835ff8f3. Mean microseconds per workload including one R595 acquisition, plan construction, graph traversal and ordered Boolean reads. All methods use the same labeled demonstration. Repeat caches plans but retraverses per question. Pair and shape memoize traversal results. Selected shares one traversal restricted to the union of requested shapes.

Questions | Repeat | Pair | Shape | Combined | Selected | Positive %
---|---:|---:|---:|---:|---:|---:
1|135.9|131.7|154.8|252.5|132.8|21.9
3|388.9|345.5|302.4|255.3|196.4|22.1
6|760.4|605.8|427.8|255.2|253.6|21.2
24|2921.7|622.3|447.5|261.4|269.4|22.3

**PASS** at six. Combined/shape time ratio 0.597 (95% interval 0.579–0.618). At degree 8 with two origins every six-probe answer was negative. At degree 24 with eight origins 61.5% were positive and combined still took 649 versus 1069 µs. At one question the unrestricted traversal spends time on unused paths. Selected and pair are close there. No statistical ranking of exploratory arms.

## R799 · Reusable plans

[Protocol](../../research/R799.md) at 94d80aad. Independent seeds. **PASS** at six. Warm combined/shape ratio 0.586 (0.561–0.610). Sharing helps even after both methods precompile. Warm shape vs combined means in µs were 116.0 vs 224.0 at one, 246.9 vs 209.3 at three, 363.6 vs 213.1 at six and 368.5 vs 220.7 at 24. Charging each seed's measured setup equally over its 16 workloads gives 368.2 vs 216.8 at six (ratio 0.589, interval 0.564–0.612). Setup is stored repeatedly in each seed's rows, count it once. Graph results never persist across calls.

## Audit and scope

Each run used 16 seed clusters of four R589 synthetic 32-node graphs at two nested outdegrees (8 and 24) and two nested origin counts (2 and 8). Four shuffled rounds of six labels with distinct targets per label share prefixes. All timed outputs matched stock membership and replay matched independent path languages and collisions. Extra tests enumerate all four-bit mask pairs and exercise repeated queries, empty graphs and colocated origins. Mean of workload medians over five interleaved measurements, paired seed percentile bootstrap with 10000 draws. Raw nanoseconds, median and range summaries in [R798](summary.json) and [R799](../r799/summary.json). CPU 2, AMD EPYC 9V74, uncontrolled frequency and host load, CPython 3.12.14 integer operations, GC disabled around timed calls, one graph per batch. NumPy 2.3.5, SciPy 1.17.0 and scikit-learn 1.8.0 environment.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D/a" "$D/b"
taskset -c 2 python scripts/r798.py "$D/a"
python scripts/check_r798.py "$D/a"
taskset -c 2 python scripts/r799.py "$D/b"
python scripts/r799.py "$D/b" --check
python scripts/test_boolean_queries.py
```

These are classical execution controls only. H1/H2/H3 NOT_RUN here. No model calls in the executor. No peak RAM, teacher, natural text interpretation or generator cost comparison. Supplied graph creation is outside timing. No inference about historical failure. Next test whether target-directed reverse search including index construction reverses the result for sparse query sets.
