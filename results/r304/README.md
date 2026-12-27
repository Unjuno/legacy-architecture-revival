# R304 · The first resident win ranged from seven to nine searches

**H09 UNCERTAIN for the exact seven-search crossover.** Streaming won
through six in every sequence. The resident index first won at seven
in 17 sequences, eight in four and nine in three. At seven the mean
difference was only 4.94 ms and all three 99% ratio intervals included
one. The [R303 projection](../r303/README.md) describes the pooled
crossing but cannot guarantee a switch at seven.

|Searches|Streaming cumulative ms|Indexed cumulative ms|Indexed wins /24|
|---:|---:|---:|---:|
|1|80.54|516.36|0|
|6|467.86|535.40|0|
|7|543.19|538.25|17|
|8|619.81|541.68|21|
|9|697.00|545.23|24|
|12|932.06|553.81|24|

For a known horizon on this host, prefer streaming through six and
indexing for nine to twelve if memory permits. Seven and eight are
sensitive to workload and host variation. These are choices before
starting. Building the index after six streamed searches would still
pay its full 511.14 ms mean setup. After the first request resident
scans averaged 3.40 ms versus 77.41 ms streaming. Mean native peak
was 84757 KiB resident and 2304 KiB streaming.

|R300 block|S/R at six, 99%|S/R at seven, 99%|
|---|---|---|
|30001|0.870 [0.780,0.937]|1.005 [0.912,1.076]|
|30002|0.881 [0.811,0.936]|1.016 [0.937,1.080]|
|30003|0.871 [0.798,0.938]|1.006 [0.921,1.080]|

## Replay and limitations

Run `bash scripts/replay_r304.sh /tmp/new304` with the R303 environment
and R300 task file. [Registration](../../research/R304.md) and meta.json
identify design and host. Linux, GCC C++17 AVX2/POPCNT, one pinned
thread, uncontrolled clock, integer losses, uint8 endpoints, one scan
at a time. Input and output I/O excluded. Peak includes a shared-size
output buffer. Each runs.jsonl line links to its zero-based two-digit
binary file. Each file concatenates twelve R303 five-state shortlists
in key order, each 1024 rows of 12 bytes. Raw times are ns, summary
times ms. Warm means cover positions 2–12. The runner compared every
byte before saving a single copy. Independent validation checked
294912 rows for order, reachability, minimality and trace loss.

Only eight paired processes per block. The intervals do not cover
hardware changes. No inference, power or H1–3 claim. Next compare a
compact index storing only transitions and minimality masks against
both endpoints of this memory versus repeated-work tradeoff.
