# R383 · Reuse the retrieved bank to bound exact search

[Protocol](../../research/R383.md) · [Workers](meta.json) · [Raw](tasks.jsonl.gz)
· [Audit](audit.json) · [Summary](summary.json)

Run `bash scripts/replay_r383.sh /tmp/new-r383` from a full checkout with
[R381](../r381/README.md). Collection be37208. To recheck the stored
statistics run `python scripts/test_r383.py results/r383` and
`python scripts/r383_analysis.py results/r383`. The latter reads audit.json.
Output equivalence is checked during collection and requires replay
to verify again. The compact timing records omit duplicate predictions.

## Why the first answer can be wrong

The R382 packed full index returns 1024 candidates after 36 observations.
After two further batches of six, F verifies the first candidate and B
uses R348 to minimize integer weighted mismatches over the bank before
verification. U has no bound. All arms use the same R367 search.
A reachable, canonical, minimal five-state binary table is feasible.
If its recomputed loss is integer L, no global optimum exceeds L.
The initial exclusive pruning threshold L+1 retains every branch that
can tie or improve L. The first feasible leaf under this threshold
resumes normal strict improvement in the original traversal order.
This preserves the original tie choice even when the bank omits it.

|Initial bound|Optimal cost hits|Different table at optimum|Nodes|Build s|Total s|
|---|---:|---:|---:|---:|---:|
|U|—|—|6,099,354|5.995|7.217|
|F|133|1|3,720,071|3.376|4.579|
|B|381|5|1,768,812|1.264|2.435|

The independent NumPy audit expands all strings through length eight
for every bank entry and checks first-minimum identity, costs and node
ordering. Native tests reject invalid, unreachable and nonminimal tables.
All 3456 runs matched R381 full ordered pools, traces, costs, tables,
labels and scores. Directly adopting B would change eight tables.
Reused performance remains 352/384 exact languages. No new accuracy test.

## Paired decisions

B saved 71.00% of visits [67.42, 74.85]% and 66.27% of native time
[63.27, 69.13]% against U. Both PASS under the registered 97.5%
cohort intervals. B spent 0.015 s inside build initializing search,
ranking and checking bounds. Worker peak across all arms was
15756–16180 KiB. Replicate totals for B ranged 2.441–2.654 s
(median 2.525), U 7.333–7.610 s (median 7.565).

Three shuffled repeats per seed, 27 processes, Xeon Platinum 8573C,
uncontrolled clock, CPU 0, single thread, one task at a time, GCC
14.2 -O3 AVX2 POPCNT. Total sums per-task median nanoseconds plus
one median index setup per 128 tasks. Stage medians need not add.
Includes simulated acquisition, retrieval, selection, construction and
128 length-70 predictions per task. Excludes external response delays,
fixture creation, calibration, transport, compilation and audit. Peaks
exclude Python. Intervals condition on setup and host. No power data.

This 2.96x comparison isolates a classical optimization on synthetic
tasks. It cannot establish H2 or H3 against neural systems. Next test
the same bound under reduced retrieval width, where bank misses may
increase search enough to erase savings in selection.
