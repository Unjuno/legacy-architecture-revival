# Partial caching on repeated five-state reconstruction

[Protocol](../../research/R305.md) · [Raw paired times](runs.jsonl) ·
[Environment](meta.json) · [Summary](summary.json)

Run from the checkout with R300 tasks and R304 binaries available.

```sh
bash scripts/replay_r305.sh /tmp/fresh-r305
```

R305 reuses the R303 scoring loop. C stores ten byte transitions
and a 32-bit mask of minimal accepting sets for each of 160675
reachable graphs. S recomputes these per search. R also indexes
word endpoints and uses the R225 vectorized scorer. Only S vs C
isolates the savings from reusing graph enumeration and refinement.
All three take 40 observations and emit the same ordered 1024
candidates per request. Each process is pinned to one logical CPU,
clock uncontrolled, C++17 integer operations, batch one, GCC -O3
-mavx2 -mpopcnt. One fresh process per method and sequence, 24
sequences of 12 requests. Setup and all searches timed in ns.
Peak is Linux VmHWM in KiB including output buffers. Excludes
process launch, input parsing, final serialization and evaluation.
Replay checks all bytes against [R304](../r304) before retaining
timings and independently checks the reference rows. Timings exclude
the offline check. No generator calls in any search path.

## H09 engineering subtest PASS

|Mode|Mean cumulative ms at 1|6|9|12|Mean peak KiB|
|---|---:|---:|---:|---:|---:|
|S|77.63|457.95|688.50|920.43|2304.5|
|C|79.31|379.88|561.29|740.50|4819.0|
|R|520.63|538.73|548.66|558.27|84755.8|

At six, paired 99% bootstrap intervals for C/S and C/R time
ratios were 0.802–0.855 and 0.686–0.725. C/R peak ratio was
0.0567–0.0571. All 288 lists matched, 294912 rows verified.
For a known horizon C had the lowest mean at two through eight,
R at nine through twelve. Those boundaries are descriptive.
A warm C scan still costs 60.11 ms versus R's 3.42 ms. Recomputing
endpoints and scalar scoring remain coupled. Next isolate endpoint
reuse by retaining only short prefixes with the same scalar scorer.
This replay concerns construction. H1–3 and deployment costs NOT_RUN.
