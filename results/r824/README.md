# R824–826 | Admission and capacity for inverse source masks

Keep early stopping for known one-off targets. For frequent target reuse and a short immutable session, the existing unrestricted source cache remains competitive. If a hard payload limit applies, test a simple FIFO first. The learned admission table did not earn its extra machinery on these synthetic workloads. These studies concern admission to a Boolean FAUSTUS executor, without model calls at query time.

## Identical 12-entry budget

[Plan](../../research/R824.md) 9de252d2. Replayed R823 summary exactly. The new [bounded executor](../../experiments/faustus_minimal/bounded_sources.py) stores at most two complete reachable-source masks per target-label entry. The second is filled only when needed. Bypassed searches can stop at two active starts and never store partial masks. Evict least recently used entries. The first rule always admits. The second waits for a repeated target-label. The label rule admits once any target repeats for that label. Seen-key bits per label and the repeated-label set survive eviction. Early and unlimited are R820 lazy traversal and R822 lazy persistent masks.

Train on 384 archived sessions from R821–823 using only the query sequences. The offline label indicates another request for that target-label later in the same session. The [table](training.json) stores batch quartile, previously seen flag, label reuse flag, negative count, positive count and decision. Use add-one smoothing and admit at probability at least one half. Four of 16 combinations are unreachable since a repeated key implies a repeated label. Fit including file reads took median 58.0 ms over five runs. No online fitting or future access. The table ignores eviction risk and the cost of a missed search.

Mean µs per 96-question session | Early | Unlimited | Immediate | Second | Label | Learned | FIFO
---|---:|---:|---:|---:|---:|---:|---:
[R824](summary.json) |726.2|594.3|687.9|704.1|679.2|673.7|—
[R825](../r825/summary.json) |810.5|622.3|715.4|741.2|701.9|718.2|683.0

**R824 FAIL** for 5% savings over the fastest bounded or early control. Learned time ratio 0.992 (95% interval 0.962–1.037). Learned averaged 30.5 hits and 15.3 evictions vs 27.6 and 8.4 for the label rule. Additional hits did not reliably reduce total time. At zero recurring labels the learned rule averaged 832 µs against 723 for early. With all six recurring it took 497 vs 691. Mean traced peak was 53251 B learned vs 53063 B unlimited. A limit on payload count does not cap total bytes.

**R825 UNCERTAIN**. [Plan](../../research/R825.md) 4454cfd8. A [FIFO](../../experiments/faustus_minimal/source_masks.py) stores 24 individual target-shape masks with insertion-order eviction. Both layouts allow at most 24 masks. Key granularity, admission, eviction and metadata differ. Hits per mask and per target-label are not comparable. FIFO time / fastest eligible comparator 0.973 (97.5% interval 0.942–1.022), peak / learned 0.972 (0.967–0.977). The memory test passed but 5% time savings remained uncertain. Unlimited is outside the bounded gate.

## Isolate capacity under FIFO

[R826 plan](../../research/R826.md) 170c6a64. [Results](../r826/summary.json). Mean session time and mean separate traced peak. Counts are averages of per-session maximum resident masks and eviction totals.

Capacity | Time µs | Peak B | Resident masks | Evictions
---|---:|---:|---:|---:
Early stopping |943.3|50843|—|—
8 |964.8|51643|8.0|92.8
24 |778.6|53074|24.0|54.3
48 |754.0|54182|43.8|30.3
Unlimited |748.6|54774|73.9|0

**FAIL** for the joint 48-mask gate. Time / unlimited 1.007 (0.959–1.046) met the 5% slowdown limit. Peak ratio 0.989 (0.986–0.992) missed the 2% reduction. Session peak includes the lazy graph index and outputs. Even the early path required about 51 kB. This does not isolate the incremental size of each mask. At six recurring labels the 48-mask and unlimited peaks matched. Next separate persistent index, retained masks and temporary traversal allocations before trying a different memory policy.

## Reproduction and limits

CPython 3.12.14, AMD EPYC 9V74 CPU 2, uncontrolled clock and host load, integer masks, requirements.txt scientific stack. Independent seed ranges 82401–82416, 82501–82516 and 82601–82616. Each seed uses two R820 native 96-node graphs at mean degree 14 and 18. Use 16 batches of six questions, with 0/2/4/6 recurring labels. Each recurring label cycles four targets crossed with four origin sets. Other targets appear once. All 96 full question keys are unique. Labels and node assignments are shuffled by seed. No updates, mixed reuse within a label, semantic text or teacher comparison. H1/H2/H3 NOT_RUN here.

Timings include acquisition, index build, admission, answers and release. Five interleaved measurements with GC disabled, mean of session medians. Raw vectors in runs.jsonl give total, build, answer and release ns. Peaks in peaks.jsonl are single fixed-order tracemalloc passes excluding inputs and offline training, not RSS. Intervals use 10000 paired whole-seed draws retaining all eight sessions per seed. Recompute the minimum per draw for R824 and R825. R825 and R826 use 97.5% two-sided intervals for two metrics. Compare methods within each run. Cross-run CPU variation is visible. No power or monetary measurements.

All responses matched stock and independent path languages. Separate replay audited capacity, hit and eviction counts. One-slot tests exercise forced eviction, repeated nodes, empty starts and duplicate markers. R824 summary reproduced exactly after adding the FIFO check. Use the repository root and retain the published R821–823 data.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python scripts/test_boolean_queries.py
python scripts/test_bounded_sources.py
D=$(mktemp -d)
for i in 824 825 826; do
  mkdir "$D/$i"
  taskset -c 2 python scripts/r$i.py "$D/$i"
  python scripts/check_r$i.py "$D/$i"
done
```
