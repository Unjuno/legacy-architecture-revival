# R573–574 · Compare unresolved differences, reuse decision prefixes

[Previous task](../r571/README.md), [dominance protocol](../../research/R573.md)
and [reuse protocol](../../research/R574.md). R572 replay passed
for 92,160 transcripts before collection. Each new experiment uses
512 synthetic groups of eight words in four fresh streams, with
eight fields in four chains. Earlier input orbits excluded. For
each decision the interface supplies truthful cross-chain comparisons.

## R573 · PASS for single use

For two words, the first differing field in a linear extension
must have no predecessor among their differences. Conversely one
can place all predecessors of such a field first and then that
field. If every possible first difference favors one word, discard
the other. Universal dominance is transitive, so a discarded word
need not participate in later comparisons. For every surviving
pair, vote for each pair of opposite minimal differences. These
fields must be incomparable. Ask the highest count with ID ties
and update transitive closure. Each answer adds an ordering fact,
so termination takes at most 24 cross-chain queries here.
This procedure requires no representation indexed by hidden orders.

|Policy|Mean μs for one use|Mean questions|
|---|---:|---:|
|Compiled entropy|471.78|2.686|
|Direct scan|23.66|7.119|
|Scan with closure|31.62|6.209|
|First dispute|55.84|3.246|
|Vote|84.37|2.924|

Vote's half-time margin was 151.52 μs [128.69, 174.36] and
additional calls 0.238 [0.164, 0.312] at paired 97.5% confidence.
The scan was fastest locally. Caching alone did not close the
question gap. At 90 uses voting from scratch cost 4.83 ms vs
0.73 ms for compiled entropy, motivating the second run.

## R574 · PASS for reuse vs recomputation

[Raw summary](../r574/report.json). Cache the question selected
at an answer prefix. Each child carries survivors and closure
conditioned on that prefix. Ask again on each new decision.
Lazy expansion resolves only reached nodes. Eager compilation
expands both branches recursively before serving. The compiled
entropy control uses R571 factored masks. Each horizon starts
with a new builder. No cache crosses groups.

|Policy|One use μs|90 uses μs|Median 90 uses μs|Calls per use at 90|
|---|---:|---:|---:|---:|
|Compiled entropy|570.43|506.59|444.10|2.744|
|Uncached vote|74.12|5112.43|4511.36|2.960|
|Lazy vote|87.71|324.62|279.45|2.960|
|Eager vote|184.89|589.59|269.44|2.960|

At 90 uses, half uncached vote minus lazy was 2.232 ms
[2.042, 2.421] at 95%. All three voting policies asked identical
questions. Mean expanded nodes including leaves were 3.98 for
lazy at one use and 19.93 at 90 vs 22.28 eager. This counts
expanded nodes, excluding pending states. RAM was not measured.
Eager had a slightly lower median than lazy and a 60.84 ms
maximum. A 50.40 ms compiled single-use outlier also remains.
No reliable eager vs lazy ranking follows from these means.

The comparison with compiled entropy is descriptive. Dividing
the 181.98 μs group saving by about 19.41 extra replies per
90 decisions gives roughly 9.4 μs added serial latency for
parity at the means. Consider lazy voting with inexpensive local
replies and compiled entropy for costly answers. Next measure
tree growth and reuse on more chains where ordered-world
compilation becomes prohibitive. These are classical controls,
with no H2 teacher or H3 neural comparison.

## Reproduce

Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0. Pinned CPU, batch
one group, integer masks, floating entropy, randomized method
order, one session per run. See meta.json and runs.jsonl.
Costs include construction, execution, local callbacks and logging,
plus setup over 10,000 groups. Report ns arrays give min, median
and max. R573 stores separate build and execution time. R574
stores complete times and the two build durations. One-use
answers repeat the first order from the 90-order sample.
No human delay or energy charge. CIs pair groups, not orders.
The R572 encoding and independent closure check cover 230,400
and 184,320 transcripts respectively. R574 also verifies lazy
node counts from distinct prefixes. Use fresh output paths.

```sh
export OPENBLAS_NUM_THREADS=1
python scripts/r573.py /tmp/new573
python scripts/r573.py /tmp/new573 check
python scripts/r574.py /tmp/new574
python scripts/check_r574.py /tmp/new574
```
