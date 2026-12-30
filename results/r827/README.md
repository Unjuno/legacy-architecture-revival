# R827–830 | Most retained bytes were in the reverse index

Keep source-mask semantics and replace per-destination lists where the input contract permits it. On 96-node sessions, immutable byte buckets cut mean traced peak by 42.4% with no demonstrated speed penalty beyond the 5% margin. On a separate 256-plan deployment test they reduced total end RSS by 30.9%. For a single plan absolute RSS differed by only 26.5 KiB. No evidence here about a neural teacher.

## Attribution

Replayed R826 summary byte-identically. [R827 plan](../../research/R827.md) 5cbb5206, [results](summary.json). Means in bytes. Index and cache are logical object sizes after the session. Build, end and excess are separate tracemalloc observations.

Mask cap | Index | Cache | After build | End | Max batch excess
---|---:|---:|---:|---:|---:
None|46463|8461|51383|62323|4115
24|46463|3932|51383|58614|4162

**PASS**. The unrestricted index fraction of combined object bytes was 84.59% (95% interval 84.05–85.12%). Identity-deduplicated predecessor containers include shared column arrays once. The cache includes dictionary, key tuples and distinct mask integers. Exclude input node integers, empty tuple singleton, state IDs, other closure and grammar overhead. Logical ownership approximates size, not freed bytes. For each batch, excess is the reset traced peak minus the larger live checkpoint immediately before or after answering, with output discarded. Report the mean session maximum. This is an indicator of temporary pressure, not an exact partition of RSS. Do not add the columns.

## Layout intervention

[Implementation](../../experiments/faustus_minimal/column_queries.py) and [entry point](../../experiments/faustus_minimal/source_masks.py). Use compile_sources with layout='bytes' or layout='tuple'. Defaults remain unchanged. Callers supply immutable graph contents during use, contiguous IDs from zero, Boolean inverse flags and internal edges. Byte buckets support up to 256 vertices. Tuples reference original integer objects. One singleton is created per source then concatenated in edge order for each retained edge. Empty and singleton buckets can share objects. Traversal still receives the same integer sequence including duplicates. Constructing a bucket of length k this way can copy on the order of k squared elements. Avoid assuming the result transfers to highly concentrated fan-in.

[R828 plan](../../research/R828.md) 65e356b3, [results](../r828/summary.json). 96 nodes, unrestricted source masks. Session µs include acquisition, compilation, 16 batches and release. Bytes are mean separate traced observations including retained outputs.

Buckets | Session µs | After build B | End B | Peak B
---|---:|---:|---:|---:
Lazy lists|660.98|51827|65345|69792
Tuples|638.18|26850|40270|44717
Bytes|656.97|22261|35723|40170

**PASS** for bytes/list. Mean time ratio 0.994 (97.5% interval 0.958–1.030), peak 0.576 (0.565–0.586). Tuples were a diagnostic comparison. The traced pass includes compilation and outputs, excluding graph inputs and interpreter baseline. Checkpoint protocols differ from R827.

## Whole processes

[R829 plan](../../research/R829.md) c0ff60df, [results](../r829/summary.json). 48 fresh CPython children, one per seed and layout with rotated order, PYTHONHASHSEED=0 and no NumPy import in the child. Each streams 256 independent 96-node graphs with uniform outdegree alternating 14/18 and six distinct starts. Retain plans, caches and six-label answers while discarding graph inputs. This differs from R828's skewed graph sessions. Absolute Linux smaps_rollup mean RSS in KiB including shared pages after collection.

Plans | Lists | Tuples | Bytes
---|---:|---:|---:
0|11461.5|11460.5|11460.8
1|11647.5|11620.5|11621.0
64|15144.3|13344.5|13156.0
256|25690.5|18491.3|17760.0

**PASS** at 256. End RSS ratio 0.6913 (95% interval 0.6912–0.6914). Mean VmHWM at the last checkpoint was 25690.5 vs 17760.0 KiB. This high-water mark is read from process status separately from RSS. Intervals are conditional on this host and workload, not across allocators or hardware. The parent checked every answer against independent path languages for all 4096 graphs and all three child layouts.

## Beyond 256 nodes

[R830 plan](../../research/R830.md) 1becba17, [results](../r830/summary.json). **PASS** at 384 vertices. Tuples vs lazy lists reduced session mean from 1841.13 to 1691.27 µs (ratio 0.919, 97.5% interval 0.880–0.956) and mean traced peak from 213352 to 115009 B (ratio 0.539, 0.528–0.551). This comparison did not measure process RSS. The 384-node layout reuses Python node integers already present in the input, so the measured peak does not price creating those integers. Tuple construction is a candidate for sparse immutable larger graphs. Next stress destination skew and parallel edges against append-then-freeze before recommending a default.

## Audit and reproduction

CPython 3.12.14 on AMD EPYC 9V74 CPU 2, uncontrolled frequency and host load. Use requirements.txt scientific dependencies for analysis. R827/R828/R830 use the R824 native graphs with mean degree 14 or 18, 0/2/4/6 recurring labels, 16 sequential six-probe batches and unrestricted masks except R827's additional capped arm. R830 samples 96 target candidates across 384 nodes. Integer operations, no external model. R828/R830 use five shuffled cold timings with GC disabled per method and workload. Raw timing vectors in ns and summary means in µs list total, build, answering and release. Report means of session medians. Separate allocation pass after collection, rotating layout order. Raw triples are live after build, live after answers and peak in bytes. Median times and ranges accompany summaries. Each study has 16 independent seed clusters, 82701–82716 through 83001–83016. Paired bootstrap, 10000 whole-seed draws, study number as analysis seed. R828/R830 require 97.5% upper bounds at most 1.05 for time and 0.80 for peak. R827 requires a 95% lower bound of 70% on index share. R829 requires a 95% upper ratio of 0.90. No energy or real semantic data. H1/H2/H3 vs learned representations and neural baselines remain NOT_RUN.

All synthetic timing outputs matched stock and independent path-language checks. Exact adjacency verification includes order and duplicate preservation. Dedicated boundary tests cover node 255, a 130-edge repeated bucket, cycles, colocated markers, empty starts and rejection of 257 vertices for bytes.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
python scripts/test_byte_columns.py
python scripts/test_boolean_queries.py
python scripts/test_bounded_sources.py
for i in 827 828 829 830; do
  mkdir "$D/$i"
  taskset -c 2 python scripts/r$i.py "$D/$i"
done
python scripts/check_r828.py "$D/828"
python scripts/check_r829.py "$D/829"
python scripts/r830.py "$D/830" --check
```
