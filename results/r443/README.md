# R443 · Compression removes eviction from the reusable grid

[Protocol](../../research/R443.md) af18c98 · Collection 1300b4a
· Analysis 53bbed8 · [Host](meta.json) · [Raw](runs.jsonl)
· [Prefix results](summary.json) · [Packed data](44001M.bin)

**Primary H09 local PASS on mixed M, UNCERTAIN on shifted S**
for both registered comparisons. P fits every reusable R435 key
in 267778 resident bytes versus 318388 for R442 LRU E and
321448–321816 for CART T. P pays for all 11505 solves and packing
before serving requests. It never evicts and still solves the
continuous early-rate bypass cases. P and E return identical
quantized schedules. Compression is lossless relative to these
schedules. Quantizing continuous inputs remains approximate.

## Four-session results

Median cumulative wall time includes creation, in-memory generation
or lookup, validation, execution and release. Avoidable cost adds
80 µs per expected probe equivalent above optimum. T pays R419
labeling, fitting, packing and local loading. P setup is the median
of its initial builds. All times in ms.

|Seed|Order|P setup|P avoidable|E avoidable|T avoidable|P CPU saving vs E|P avoidable saving vs T|
|---|---|---:|---:|---:|---:|---:|---:|
|44001|M|162.04|280.53|943.90|329.91|71.36%|14.97%|
|44002|M|171.69|322.63|967.84|339.70|67.63%|5.02%|
|44003|M|166.28|292.72|945.54|326.80|70.11%|10.43%|
|44001|S|170.20|289.31|463.88|326.73|38.83%|11.45%|
|44002|S|214.91|340.15|405.82|338.10|16.75%|−0.61%|
|44003|S|164.47|282.73|409.88|321.75|32.15%|12.13%|

T remained faster on CPU alone (109–127 ms vs 266–326 ms P).
Restoring common expected work puts P's modeled total savings vs
T between −0.0014% and 0.0331%. External latency is assumed.
R442's mandatory insertion bound does not apply to a compressed
representation holding all keys. No peak memory or H1/H2/H3 claim.

## Format and verification

The file contains ten little-endian uint32 dictionary offsets,
11505 uint16 row IDs, 7196 distinct rows of ten 12-bit references
each and 11397 distinct position-specific chunks of 12 bytes each.
Each chunk stores sixteen six-bit batch lengths minus one, low
bits first. Two final actions are zero-padded in encoded space.
Total 40 + 23010 + 107940 + 136764 = 267754 bytes plus 24 bytes
of vector state. Offline hash tables, temporary buffers, shared
output and audit arrays are excluded from the resident budget.

Run `bash scripts/replay_r443.sh /tmp/new-r443` with R442 dependencies.
All six archived files agree. An independent Python unpacker
verified offsets, reference coverage, padding and all 11505 rows
against direct DP. The maximum absolute difference from closed-form
Bellman costs was below 4.3e-14. Every collection checked 4320000
outputs and execution traces against R441. Raw schema follows
[R442](../r442/README.md), with P solves counting online bypass
calls only. The 11505 offline solves are charged in setup.

The [repeat](repeat_summary.json) passed both comparisons in both
orders with the same archive bytes. Mixed CPU savings vs E were
69.14–71.03%, shifted 28.27–31.44%. Shifted avoidable savings
vs T were 9.83–12.90%. This leaves the primary shifted result
uncertain. The mixed primary minimum was close to the 5% threshold.

Three shuffled passes, same R441 inputs, seeds and paired fits.
Single Xeon 8573C core 0, uncontrolled 2300 MHz snapshot, GCC 14.2
-O3 -mavx2, double DP, scalar requests. Audit serialization after
setup is outside service timing and can warm memory. No disk restore
in the deployment path. Excludes shared input generation, energy and
process startup. Reused workloads informed format preflight. Ranges
are descriptive. Next compare P with T on fresh continuous inputs
and measured resident-only processes, isolating peak RAM from the
large temporary packing workspace and reference arrays.
