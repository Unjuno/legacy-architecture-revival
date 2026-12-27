# R306 · How much prefix traversal can be removed?

[Protocol](../../research/R306.md) · [Raw](runs.jsonl) · [Summary](summary.json)
· [Environment](meta.json)

Run with R300 tasks and verified R304 binaries present.

```sh
bash scripts/replay_r306.sh /tmp/fresh-r306
python scripts/test_r306.py /tmp/fresh-r306
```

Synthetic replay of 24 sequences of 12 requests, 40 observations
per request. Three new processes per sequence, six balanced orders.
Each stores 160675 reachable five-state graphs and minimality masks.
C recomputes endpoints for observed words and their prefixes.
P and Q also precompute all binary words including the empty word
through depth four and six respectively. They copy 31 or 127 bytes
per graph per search before traversing remaining nodes. Identical
integer scalar scoring and ordered top 1024. No learned calls.

Single pinned logical CPU, unmanaged clock, batch one, GCC C++17
-O3 -mavx2 -mpopcnt. Raw setup and search times in ns from steady
clock. Each cumulative time runs from cache construction through
output buffer completion, including prior request cleanup. Final
cleanup, process launch, input parsing, output serialization and
independent validation excluded. Peak Linux VmHWM includes buffers.
Checks compare each list byte for byte with R304 and revalidate
the reference rows. Warm averages exclude request one.

## H09 local test PASS

|Mode|Setup ms|Warm ms|Six cumulative ms|Mean peak KiB|Mean uncached prefixes|
|---|---:|---:|---:|---:|---:|
|C|16.83|61.71|395.63|4830|113.35|
|P|27.04|48.79|325.68|9696.83|84.45|
|Q|63.36|36.59|283.72|24755.83|39.73|

All 288 lists matched and 294912 reference rows passed validation.
Paired sequence bootstrap 99% intervals were 0.765–0.884 for P/C
time at six and 9678.7–9717.7 KiB for P mean peak. P saved 17.7%
at six within 12 MiB. C remains preferable under a 6 MiB cap.
Q first beats P in the mean at three requests but exceeds 12 MiB.
That crossover is exploratory. The independent trace audit counts
nonempty prefixes per graph with nonzero mask. Only 44.72 more
traversals disappear on average when copying 96 more bytes in Q
versus P. Scoring still processes the same acceptance masks.

These are construction costs on reused traces. H1–3 NOT_RUN.
Next test P with adaptive acquisition and downstream execution
against the learned beam including construction and query costs.
