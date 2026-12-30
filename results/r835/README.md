# R835–837 | What can be reused after an edge replacement?

[Protocol](../../research/R835.md) · [timing and memory](summary.json) · [freshness](summary837.json)

The R595 symbolic collision table stays fixed. The optional Snapshot path
shares immutable predecessor tuples, copies affected arrays of destination
pointers and discards every derived mask on update. Unlike the forward
successor cache in transition_cache.py, this service answers Boolean
membership from reverse columns. It assumes ordered dense IDs, trusted
edge replacements and no external mutation. No generated code, neural
calls or attention. No changes to default query selection.

Mean of per-graph median microseconds, staging through first six answers.
Intervals are paired 95% seed bootstraps on ratios of means, conditional
on this host. Only the two 32-edit timing rows have formal speed gates.

|Panel / slots|Hybrid rebuild|Lazy rebuild|Clone all columns, patch buckets|Share untouched columns|Hybrid / share|Including initial hybrid setup|
|---|---:|---:|---:|---:|---:|---:|
|R835 / 1|744|697|119|100|7.47 [4.92,16.59]|1.65|
|R835 / 32|719|671|143|139|5.18 [3.77,8.54] PASS|1.56|
|R835 / 512|821|792|576|565|1.45 [1.20,1.76]|1.18|
|R837 / 32|762|693|95|96|7.90 [5.17,10.72] PASS|1.71|

The extra column sharing barely changes mean latency relative to cloning
all columns and reverses direction in R837. Both patch methods avoid
scanning all edges. They still copy the graph dictionary and edited rows,
and bucket removal and sorted insertion can each move a whole hub's
predecessor list. The 512-edit interval misses 2× (exploratory labels in
JSON apply the same threshold descriptively). Initial build plus one
update misses 2× throughout. Setup is a single observation per graph,
reused across edit counts. Neither delta discovery nor version retirement
is timed. Lazy uses the same hybrid parent. Full and lazy also materialize
the common delta during staging, even though they discard it.

Random replacements changed 0, 0 and 6 of 288 answers respectively.
R837 forced 24 positives to disappear and 24 to appear, all correct.
Its witness uses two of six origins in an isolated component, so absolute
times across panels are not a causal estimate of freshness overhead.
Independent path enumeration verified all recorded answers. Reconstructed
patches matched rebuilt ordered buckets including duplicates. R836 checks
answer replay for each child and structural equality in separate replay.

R836 mean process RSS in KiB across 16 fresh children per arm

|Arm|Empty|32 parents|32 pairs|After parent release|
|---|---:|---:|---:|---:|
|Hybrid|11617|31697|34943|34945|
|Shared|11617|31696|33494|33495|

Overlap savings 4.15% [4.12,4.17] **FAIL** vs 10%. Both retain source
graphs with shared unedited rows. Mean overlap VmHWM was 34945 vs 33495
KiB. Retiring parents did not return visible RSS here. Allocator behavior
and graph ownership limit interpretation. No simultaneous writer threads.
No H1/H2/H3 verdict, teacher comparison, real semantic evaluation, energy
or financial estimate. Next test repeated revisions with full retirement
cost and a rebuild that skips unused delta allocation.

## Replay

R835–836 runner 897cd578, R837 runner 4ddfbe4d. Linux AMD EPYC 9V74,
uncontrolled frequency, CPython 3.12.14 integer bitsets, one pinned CPU,
cyclic GC off except explicit memory checkpoints, batch one graph.
NumPy 2.3.5 for analysis. Five shuffled timings per arm and graph,
one child per seed and arm for memory. JSONL includes each answer vector,
timing or process checkpoint. Summary triples are minimum, median, maximum
of graph medians or child overlap samples. Use a fresh directory.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
taskset -c 2 python scripts/r835.py "$D"
taskset -c 2 python scripts/r837.py "$D"
python scripts/test_r835.py
python scripts/check_r835.py "$D"
python scripts/check_r837.py "$D"
~~~

For analysis alone copy the three archived JSONL files into the empty
directory instead of running the two measurement scripts. Keep assertions enabled.
