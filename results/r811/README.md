# R811–813 | Moving a routing table to larger graphs

We froze the [R810 table](../r810/policy.json) trained on 32-node graph timings and changed the graph size, then changed the implementation of its reverse branch. This isolates two different reasons to revisit calibration. All times below are measured mean µs per workload including acquisition, selection if applicable, temporary index construction and Boolean reads. The graph is supplied, no external model is used.

## R811 · Triple the graph size

[Protocol](../../research/R811.md) e22ef1c5. [Results](summary.json). R810 summary replayed byte-identically. The 32-node replication and 96-node test share label order, average degree, proportion of high-outdegree nodes and origin mix. Graphs and targets differ. Prefix-weighted positive rates were 9.51% and 8.92%.

Nodes | Selected | Reverse | Indexed forward | Sum | Assisted | Direct | Interpolated
---|---:|---:|---:|---:|---:|---:|---:
32 |131.11|103.24|123.67|98.50|96.18|98.18|95.32
96 |299.82|255.05|307.51|244.37|230.60|227.49|227.76

**UNCERTAIN** for at least 5% savings at 96. Interpolated / fastest fixed mean 0.893 (95% interval 0.852–0.952). Direct was descriptively close. No superiority test between them. Substituting measured fixed times in the chosen slots gave 4.29 µs loss at 96 versus 0.09 at 32 relative to selecting the best fixed-arm mean separately for each slot in hindsight. The largest miss was 56.2 µs at degree 14, three origins, two hubs and three probes. The table chose reverse where unindexed forward was faster. Hindsight minima use evaluation outcomes.

Audit correction. The first launch consumed different numbers of random draws before shuffling labels. All 256 paired schedules differed. Retained [excluded data](excluded/runs.jsonl) without using their timings for decisions. Reordered the larger graph's probes by the 32-node labels preserving within-label target order, then reran both sizes. The test checks the unchanged probe multiset and reproduces the rejected schedules with stream(False).

## R812 · Filter the incoming index

[Protocol](../../research/R812.md) d13d9dc6. [Results](../r812/summary.json). The optional filtered_incoming drops only relation and direction pairs never read by a transition in the supplied DFA. Thus every requested incoming list, including order and duplicates, stays identical. This assumes a fixed transition dictionary. We checked exact dictionary projection on every workload.

Registered edge occurrences fell from 393216 to 174736 across workloads (44.4% retained, not a byte measurement). Standalone index creation and disposal averaged 157.35 versus 134.88 µs. Full reverse calls fell from 260.81 to 231.77 µs. **UNCERTAIN** for 10% savings, ratio 0.889 (0.868–0.915). Scanning and testing every edge still costs time. The synthetic label mix limits generalization. Unindexed forward beat filtered reverse at one and 24 probes but lost at three and six. Do not add standalone timings to full calls.

## R813 · Change only the reverse branch

[Protocol](../../research/R813.md) bb5f1db8. [Results](../r813/summary.json). Fresh 96-node panel. Selected forward averaged 236.76 and indexed forward 281.00 µs.

Reverse branch | Always reverse | Frozen routing | Routing saving
---|---:|---:|---:
Original |249.18|205.49|43.70
Filtered |226.89|192.66|34.23

**UNCERTAIN** for 5% savings vs the best improved fixed arm. Ratio 0.849 (0.831–0.958). The table plus filtering had the lowest observed mean. Routing saved 9.47 µs less after filtering (paired difference interval 6.66–12.19 µs). Their benefits overlap because only part of the routed workload uses the reverse branch. The measured fixed-slot loss versus hindsight fell from 18.64 to 13.09 µs. A candidate for replication, with no evidence yet about amortizing calibration on this distribution. Next compare the frozen table and a size-aware table fitted only on earlier panels against the same improved fixed controls on new graphs.

## Reproduce

CPython 3.12.14 and requirements.txt scientific packages, CPU 2 AMD EPYC 9V74, uncontrolled clock and host load. Integer marker masks and table lookup. One graph workload per timed call, GC off, five shuffled repeats. All three panels use 16 independent seed clusters each, ranges 81101–81116, 81201–81216 and 81301–81316. R810 mixed setup, degrees 14 and 18, 3 or 6 origins with one hub or one low origin, both target pools, 1/3/6/24 probes. R812 and R813 use native 96-node schedules as registered. No comparisons of absolute times across runs for interaction estimates. Each size contributes 1024 prefixes. Means of workload medians and 10000 paired seed bootstrap draws. Minimum fixed mean recomputed inside each draw for R811 and R813. Small sample and competing fixed methods can widen the interval. The three gates are separate. Stored raw times in ns and summaries with medians and ranges. All timed calls matched stock. Independent path-language replay passed. Added checks for cycles, duplicate edges and irrelevant channels. R810 replay after the fixture change still reproduced its summary exactly.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
for i in 811 812 813; do
  mkdir "$D/$i"
  taskset -c 2 python scripts/r$i.py "$D/$i"
  if [ "$i" = 811 ]; then
    python scripts/check_r811.py "$D/$i"
  else
    python scripts/r$i.py "$D/$i" --check
  fi
done
python scripts/test_r811.py
python scripts/test_dispatch_shift.py
```

These are synthetic proposal membership tasks. No semantic teacher, witness production, peak RAM or energy comparison. H1/H2/H3 NOT_RUN here. Existing table construction costs remain in R810. The filtered channel set is built once on module import outside timing.
