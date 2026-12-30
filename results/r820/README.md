# R820–823 | Cache the reachable sources when the question target repeats

The useful reusable object here is a set of possible starting nodes for one target and one accepted path shape. Keep it only for an immutable graph with repeated targets. If targets are unique, the previous short-circuit search is cheaper in this panel.

## R820 · Share preparation fairly

[R819](../r817/README.md) summary replayed byte-for-byte. [Protocol](../../research/R820.md) 14048faa amended at 1567cc46. Initial fixture assertion stopped before measurement. Eight origin/target combinations per graph supply two disjoint six-label rounds each. All arms acquire the R595 demonstration once per graph session, compile both grammar and index once and reset answer caches for every batch. [Results](summary.json) show mean total µs per session.

Batches | Tuple keys | Sparse columns | Eager columns | Lazy columns
---|---:|---:|---:|---:
1|236.5|208.6|207.1|195.6
4|442.3|369.7|355.7|350.8
16|1050.9|948.4|880.1|891.0

**PASS** for at least 5% savings at 16 vs tuple keys. Lazy/tuple 0.848 (95% interval 0.835–0.861). Mean build 195.4 to 157.1 µs and answer phase 819.7 to 704.2 µs. Eager had the lowest overall mean at 16. In thin, native and rich panels, usable fractions were 22.2%, 44.6% and 63.0%. Positive rates were 0.033%, 9.31% and 35.51%. Density affects the workload and selectivity together. No assertion that pruning preserves truth between panels.

## R821 · Invert the relation

[Protocol](../../research/R821.md) 46afd4da. [Implementation](../../experiments/faustus_minimal/source_masks.py). Walk the same reversed DFA to completion, accumulating a Python integer bit per reachable start node. Revisit each product state at most once per search. The supplied DFA has no incoming transition to START. Retain this mask by target and accepting state. For each batch, intersect with the active node set. A collision requires two nonempty intersections and at least two distinct nodes in their union, or a single common node carrying at least two distinct markers. A second batch mask records such multiplicities. This suffices for Boolean membership, not marker identities, paths or proposal counts. Rebuild after graph or grammar edits. IDs must be contiguous from zero. Cache size grows with target-state pairs and bit width.

[Results](../r821/summary.json). **PASS** at 16. Cached eager took 468.6 µs vs 920.2 for the faster aggregate short-circuit control (ratio 0.509, 0.483–0.542). Complete enumeration without cross-batch caching took 1143.9 µs. The one-batch cached mean was 208.3 vs 199.0, and the four-batch interval included parity. Of 11698 source lookups in diagnostic replay, 2762 were misses, 1036 within-batch repeats and 7900 first-in-batch lookups served from previous batches. Traced mean peak was 69218 B vs 48166 B for lazy short-circuit.

## R822 · Remove target reuse

[Protocol](../../research/R822.md) 8952b279. [Results](../r822/summary.json). Same endpoints, starts and label schedule per pair. A shared uniform permutation supplies the first 24 targets four times or all 96 targets once. First four batches coincide. Means per 16-batch session.

Targets | Early eager µs | Early lazy µs | Cached eager µs | Cached lazy µs | Cached lazy mean peak B
---|---:|---:|---:|---:|---:
Repeated |868.1|940.7|451.7|438.9|48210
Distinct |891.8|902.2|1123.9|1101.7|55623

**PASS** for both preregistered margins. Lazy cached / faster aggregate early control was 0.506 (97.5% interval 0.475–0.538) with repeats and 1.235 (1.170–1.303) without repeats. Difference 0.730 (0.661–0.791). Positive rates were 11.60% and 11.51%. Some repeated targets shared the same origin set, so we tested that confound separately.

## R823 · Unique full questions

[Protocol](../../research/R823.md) 5f0bc4c2. Cross four origin sets with four six-target blocks. Every target occurs four times but all 96 (origin multiset, target, label) keys in each session are distinct. An exact answer cache would have zero hits. [Results](../r823/summary.json) **PASS** for at least 25% savings. Cached lazy averaged 435.0 µs against 764.5 for early eager and 780.1 for early lazy. Ratio to the better aggregate 0.569 (95% interval 0.539–0.604). Mean traced peak was 48547 B vs 68931 and 47971 respectively. No uniform memory advantage. Thin/native/rich ratios were 0.766/0.568/0.550. Thin was only 0.20% positive. The pooled finding does not imply the 25% target holds in every stratum.

Next compare a bounded admission rule that waits until a second request with persistent and never-cache policies at intermediate reuse and under eviction. R822 and R823 provide controlled extremes, not a production break-even estimate.

## Reproduction and limits

Use CPython 3.12.14, requirements.txt scientific dependencies, AMD EPYC 9V74 CPU 2, uncontrolled clock and host load. Integer masks, one sequential session per call, GC disabled in timing. Seeds 82001–82016, 82101–82116, 82201–82216 and 82301–82316. Per seed use the R810 mixed setup on two 96-node graphs at degrees 14 and 18, with 3/6 origins and one hub or one low-degree location. Keep original channels or replace half the usable edges in expectation with inert X or convert one third of inert edges in expectation to random allowed channels. Roll each graph into 16 batches of six Boolean probes. Raw JSONL jobs, truth and timing vectors are stored with each study. Vector order is total, build, answer and release in ns (µs in summaries). The result list remains live at timer stop. Five interleaved repeats, means of per-session medians. Independent phase medians need not sum. Bootstrap 10000 paired whole-seed resamples per experiment. R821–823 recompute the faster control in each draw, R822 uses two central 97.5% intervals. No combination of cohorts as independent trials.

All measured answers matched stock and independent path-language replay. Incoming lists matched exact projection. Edge tests include duplicate marker locations, empty batches between nonempty calls, cycles and repeated queries. Peaks in R821–823 are separate single tracemalloc passes in fixed order, not whole-process memory. Graph and job generation are outside timing. No external model, training or learned knowledge acquisition in these experiments. H1/H2/H3 relative to learned systems are NOT_RUN. No free text or complete semantic interpretation.

```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python scripts/test_boolean_queries.py
D=$(mktemp -d)
for i in 820 821 822 823; do
  mkdir "$D/$i"
  taskset -c 2 python scripts/r$i.py "$D/$i"
  if [ "$i" = 823 ]; then
    python scripts/r823.py "$D/$i" --check
  else
    python scripts/check_r$i.py "$D/$i"
  fi
done
```
