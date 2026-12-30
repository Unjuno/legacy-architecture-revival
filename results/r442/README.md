# R442 · A tree-sized LRU loses the full-cache advantage

[Protocol](../../research/R442.md) 7b71349 · Worker 44b4f9c
· Analysis 87c3446 · [Host](meta.json) · [Runs](runs.jsonl)
· [Results](summary.json)

**Local H09 FAIL in both orders.** At four sessions the 1800-row
least-recently-used cache E exceeded direct CART T's modeled
avoidable cost by 196–216% mixed and 28–45% shifted. The larger L
cache beat T in all six primary blocks. E and L produced identical
outputs. The performance limit here concerns reuse under capacity
pressure, not the accuracy of the quantized schedules.

## Four sessions of 20000 requests per block

M mixes prices and S groups the same requests and tapes by price
quartile. Solves include mandatory uncached requests (4659–4722).
Min is the offline minimum with E's keys, capacity and insertion
rule. Times include modeled excess observations at 80 µs per
equivalent. T pays R419 labeling, training and packing once.

|Seed|Order|L solves|Min solves|E solves|L ms|E ms|T ms|
|---|---|---:|---:|---:|---:|---:|---:|
|44001|M|15521|39671|64907|289.56|1007.21|331.75|
|44002|M|15545|39474|64789|281.98|1002.66|338.52|
|44003|M|15418|39463|64761|289.60|1025.61|324.65|
|44001|S|15521|17278|26908|315.66|457.44|327.65|
|44002|S|15545|17208|26560|279.34|431.67|337.51|
|44003|S|15418|17147|26549|289.50|468.74|323.73|

E uses 318388 bytes including 11505 direct indices, 1800 records
of 158 schedule bytes plus three uint16 fields, sentinel and state.
T uses 321448–321816 node bytes. L reserves about 1.84 MB.
These sizes exclude allocator metadata, code, common buffers and
audit copies. No process RSS conclusion. With common expected
observations restored, E's penalty vs T was 0.45–0.47% mixed
and 0.06–0.10% shifted. No external latency measurement.

## Limits of the miss bound

The diagnostic evicts the resident whose next use is farthest away
(including never). At a full-cache miss, exchanging an alternative
victim for this one retains the earlier-needed row. The alternative
cannot gain a hit before that earlier use, at which point the
policies can reconcile or continue the exchange. This standard
offline rule assumes equal row sizes, unit miss cost, empty start,
no prefetch and mandatory insertion. Noncacheable inputs always
pay one solve and do not change residency. Future inputs are
unavailable in service. The bound excludes alternative encodings,
selective insertion and any wall-time guarantee.

The mixed minimum still exceeds full-cache solves by over 23000
in each block. In shifted streams the difference is below 1800.
The additional gap to E is replacement-policy headroom. It cannot
be counted as a demonstrated speedup.

## Reproduction and checks

Run `bash scripts/replay_r442.sh /tmp/new-r442` and
`python scripts/check_r442.py` with R441 dependencies. The bound
matched exhaustive replacement search on 65535 cases (alphabet
four, lengths zero through seven, capacities one through three).
Each collection compared 4320000 schedules and execution traces
bytewise to [R441](../r441/README.md). Python independently replayed
LRU using an ordered dictionary. Timings include setup, generation
or lookup, validation, one fixed execution and release. Raw fields
are seed, order, pass, arm, session, setup ns, online ns, cumulative
solves, cumulative evictions and payload bytes.

[Repeat](repeat_summary.json) failed both tests again. Shifted
44002 E time rose to 738.29 ms with unchanged counts. Ranges are
descriptive only. Three shuffled trajectories per block, median
cumulative wall times. Xeon 8573C core 0, uncontrolled 2300 MHz
snapshot, GCC 14.2 -O3 -mavx2, double DP, scalar requests. Warm
tree file. Shared inputs, audit and energy excluded. Reused support
isolates capacity. No generalization or H1/H2/H3 claim.

Next test compressing the stored schedules under the same byte
budget. Count the decoding cost and every byte of indexing. This
changes how many rows fit, which replacement alone cannot do.
