# R419 · Direct compact schedules across four horizons

[Registration](../../research/R419.md) · [Host and offline costs](meta.json)
· [Trials](tasks.jsonl.gz) · [Audit](audit.jsonl) · [Execution](execution.json)
· [Intervals](summary.json)

Run `bash scripts/replay_r419.sh /tmp/new-r419` from a full checkout.
Registration 35899ea, collection 5406006. Both builders now emit
one byte per live count state. A multi-output CART tree predicts
all batch sizes by one traversal. This changes R418's MLP, output
format, rate split and DP arithmetic. Only within R419 is the
horizon isolated. The fixed executor performs no learned calls.

Use the same 2048 training specs (41900) and 384 held-out specs
(41901–3) for each horizon, excluding R416 and R418. Both orders
of short/long rates occur in both splits. Rates are known integer
percentages 1–35, unequal. The first 80% of probes are short.
Round price is 0.1–3 probe equivalents. Teachers use native double
DP. CART fits 41911–3 use minimum leaf size two and squared error.
Leaf means are rounded to nearest integer during packing. Raw text
trees list node count, then feature, children, cut and leaf slots
where applicable. No per-task search or repair follows prediction.

|Probes|Bytes emitted|DP µs /384 median [range]|Tree µs /384 median [range]|DP/tree|Mean operating excess|
|---:|---:|---:|---:|---:|---:|
|10|18|110.75 [110.59,111.14]|53.28 [53.19,54.13]|2.07×|0.039%|
|20|38|360.72 [355.19,362.68]|70.06 [68.42,70.91]|5.15×|0.082%|
|40|78|1202.28 [1192.30,1226.80]|92.43 [87.66,105.53]|12.68×|0.097%|
|80|158|4050.12 [4046.99,4054.06]|122.86 [119.40,126.18]|32.98×|0.106%|

**Local H08/H09 PASS at 80.** Construction ratio 32.98×
[32.43,33.56], relative excess [0.081,0.133]%. Central 97.5%
paired intervals over 10000 task draws within seed, averaging
fits per task. Smaller sizes are descriptive. Operating cost counts
expected probes plus priced rounds. No evidence of 33× faster
execution after construction. Only 64,63,60 of 384 predictions per
fit achieved exactly optimal cost at 80. All meet the same decision
semantics, and the 1% tolerance concerns mean excess only.

## Why the costs differ

With N probes there are 2N−2 live states. The DP considers N²−1
batch choices in total. The tree reads a path and copies and
validates 2N−2 bytes. Tree growth, memory and generalization can
change this tradeoff. Four points do not establish a scaling law.
Both methods stop on two mismatches or N−1 matches. Each legal
batch consumes at least one remaining probe. Neither stopping
condition can be reversed by unread outcomes. The integer verifier
enumerated exact zero- and one-error probabilities via products and
checked native DP relative deviation below 1e−12. It scored 1536
task/horizon pairs and all three tree outputs per pair. Native tree
outputs matched sklearn. The executor checked 2154 unique schedules
on every 10-bit input or 30 boundary/random traces for larger sizes.

## Cost boundary

Single Xeon Platinum 8573C core 0, uncontrolled 2300 MHz snapshot,
GCC 14.2 -O3 -mavx2, batch one, resident models. Seven shuffled
paired passes. Each raw timing stores pass, position, first arm
(0 DP, 1 tree), DP ns and tree ns. Sum task medians per fit.
Checks and slot writes included. At 80 the native tree occupies
321448–321816 bytes. Labeling, training and packing together took
78.39–93.88 ms per fit. Dividing by measured per-build savings
projects 8078, 9178 and 7665 uncached builds to amortize one fit.
This excludes data transfer, loading, process startup, caching,
power, peak memory and downstream excess. CPU seconds and probe
equivalents are separate. No lifetime or H1/H2/H3 claim.

Prefer exact construction for few or repeated specifications.
For many new in-distribution specifications under the mean cost
tolerance, the tree merits comparison with a precomputed exact
lookup. Next measure that comparison including population cost,
resident bytes and actual reuse, before claiming amortization.
