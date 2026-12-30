# R831–832 | A limit of incremental immutable adjacency

[R830](../r827/README.md) replayed byte-identically. Its short predecessor lists made tuple concatenation attractive. It did not exercise many edges landing in the same relation, direction and destination bucket. Here we preserve order and multiplicity even for parallel edges. The existing source-mask cache and Boolean outputs remain unchanged.

## R831 · Construction reverses under concentration

[Protocol](../../research/R831.md) 4d6a427f. [Results](summary.json). Each row reports means over paired synthetic sessions. Redirection is a probability, not a measured fraction. Peak is traced Python allocation over the session.

Redirection | Mean maximum bucket length | Old references copied by concatenation | Tuple build µs | Freeze build µs | Tuple peak B | Freeze peak B
---|---:|---:|---:|---:|---:|---:
0% |5.6|1246|801|1144|111320|187194
25% |99.1|31075|924|1206|114642|164959
75% |280.0|270084|1333|855|103918|116419

**PASS for the predicted slowdown** at 75%. Tuple / freeze build ratio 1.558 (95% interval 1.458–1.671). With no redirection it was 0.700 (0.643–0.757). At 75%, lazy lists took 737 µs to build and 995 µs for the full session. Changing destinations also changes the problem. R831 positives rose from 3.97% to 13.54%, and fewer buckets were occupied. Only within-row layout comparisons hold the query answers fixed.

## Construction cost

For a bucket of length k (nonnegative integer, edges), appending to a tuple containing j references copies those j existing references. Summing j from 0 through k−1 gives k(k−1)/2 copied old references, ignoring singleton creation. For example, length 9 entails 36. These are derived counts over measured bucket lengths, not hardware counters. Repeated appends to a Python list followed by one tuple conversion have amortized linear work in k but retain mutable storage during conversion. The freeze implementation scans every column slot.

The optional [hybrid compiler](../../experiments/faustus_minimal/column_queries.py) concatenates only the first eight entries (at most 28 copied old references). On entry nine it copies eight references into a list, records the slot, then appends. It freezes recorded slots after scanning all edges. Each slot changes representation at most once before final freezing. For the fixed DFA, total work is amortized linear in graph vertices plus edges, including initialization of the eight dense columns. This bound concerns index construction, not traversal. The threshold was chosen before R832 and is not claimed optimal.

## R832 · Hold overall time and reduce allocation

[Protocol](../../research/R832.md) 94b3a4bc. [Results](../r832/summary.json). New graphs. Mean full session µs and mean peak traced bytes. These rows use different seeds from R831.

Redirection | List µs | Tuple µs | Freeze µs | Hybrid µs | List B | Hybrid B
---|---:|---:|---:|---:|---:|---:
0% |1763.6|1614.4|1963.2|1715.5|213582|115058
25% |1207.8|1219.1|1375.2|1197.6|181802|102518
75% |904.2|1645.3|1017.2|967.4|122144|94240
Equal weights |1291.9|1493.0|1451.9|1293.5|172510|103939

**PASS** for this mix. Hybrid / fastest aggregate fixed mean 1.001 (97.5% interval 0.981–1.025). Peak / list 0.603 (0.597–0.609). This is a memory saving at comparable time. At 75% concentration, list was faster by more than the aggregate tolerance. At zero redirection incremental tuples were fastest. Use the hybrid as an optional memory-oriented layout on variable fan-in, via compile_sources(graph, table, layout='hybrid'). Existing defaults unchanged. Before changing them, test whole-process RSS with many simultaneously resident plans under skew, including transient allocation while freezing and small numbers of live plans.

## Reproduction and scope

CPython 3.12.14, AMD EPYC 9V74 CPU 2, uncontrolled host load and clock, requirements.txt scientific dependencies. R831 verification on CPU 1 overlapped part of R832 measurement. Integer execution with one cold immutable graph per session. Seeds 83101–83116 and 83201–83216. Each independent seed supplies 384-node R824 graphs with mean outdegrees 14 and 18, four recurring labels, and three nested redirection probabilities. Keep all start nodes and probe schedules paired. Force Reference Resolution to the chosen destination in every batch. Six questions per batch, 16 batches, including repeated full questions. These are synthetic stress tests, not natural demand estimates.

Five interleaved repetitions with GC disabled. Raw vectors in runs.jsonl give total, build, answer and release in ns, including R595 acquisition and construction but excluding input generation. Per-session medians averaged equally. Separate rotated profiling pass with full collection before each arm. peaks.jsonl contains traced live bytes after construction, live bytes after answers and peak, outputs retained. These are not process RSS. Each summary reports means, session medians and ranges. Bucket statistics are mean occupied count, mean maximum length and mean implied old references copied. Use paired percentile intervals from 10000 whole-seed draws with all levels retained. R832 recomputes the fastest aggregate fixed comparator per draw, requires time upper <=1.05 and peak upper <=0.80. Only R831's 75% build contrast and R832's joint aggregate gate are primary.

All outputs matched stock and independent path-language checks. Verified ordered adjacency for every layout, unchanged source and relation sequences, nested destinations and final immutable neighbor buckets. Tests exercise lengths 0, 1, 7, 8, 9, 10 and 511 plus cycles, duplicate edges and co-located markers. No neural teacher, language interpretation or power comparison. H1/H2/H3 remain NOT_RUN here.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D/a" "$D/b"
taskset -c 2 python scripts/r831.py "$D/a"
python scripts/check_r831.py "$D/a"
taskset -c 2 python scripts/r832.py "$D/b"
python scripts/r832.py "$D/b" --check
python scripts/test_byte_columns.py
python scripts/test_boolean_queries.py
python scripts/test_bounded_sources.py
```
