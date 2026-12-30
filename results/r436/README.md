# R436 · Empty caches need enough repeated keys

[Protocol](../../research/R436.md) 90c1b5f · Collection 7d19aae
· [Host](meta.json) · [Raw timings](runs.jsonl) · [Summary](summary.json)

Run `bash scripts/replay_r436.sh /tmp/new-r436` with R435 dependencies.
The exact A and dense half-step H paths use R435 code. D uses H keys
and a zeroed directory of 11505 unsigned 16-bit entries. Each nonzero
entry points to one initialized 158-byte policy. D reserves space
for the smaller of request count and 11505 policies, without clearing
the payload. All arms use the same preallocated output buffer.

## Broad workload

**Local H09 primary run PASS for both tests.** H saved at least 20%
vs A at both 8192 and 20000 requests in every block. D saved
37.69–43.29% vs H at 16 requests. No key repeated at 16 in any
broad block. D did not consistently beat exact computation there.
D requested 25538 bytes at 16 vs 1817790 for H, excluding allocator
metadata. At 20000 D reserves 23010 bytes more than H.

|Requests|Exact solves for H and D|A ms|H ms|D ms|
|---:|---:|---:|---:|---:|
|1|1|0.0115|0.2018|0.0134|
|16|16|0.1891|0.4012|0.2275|
|64|64|0.904|1.009|0.857|
|256|252–255|3.458|3.689|3.645|
|1024|965–979|14.337|13.479|12.822|
|4096|3349–3378|56.051|51.216|49.235|
|8192|5630–5663|117.391|80.971|82.659|
|20000|9256–9336|283.126|142.610|139.185|

Median of the three block medians. The first sustained 20% advantage
for H through the last measured prefix occurred at 4096, 8192 and
8192 by seed. D first reached it at 8192 in all three. In the
concentrated stress distribution both reached it by 256 in each
block. Prefixes are nested and the timing grid is sparse. These
are observed session sizes, not a precise crossover.

## Repeat and limits

The [repeat](repeat_summary.json) gave H UNCERTAIN and D PASS.
At 8192, H saved only 13.55% for seed 43502. D saved 55.63–61.26%
over H at 16. Descriptively D sustained 20% savings over A from
8192 in all blocks in both runs. At 16, exact computation won all
repeat blocks. Prefer A for short, dispersed sessions. Test D on
fresh session lengths and inputs before choosing a switching rule.

Every collection compared 1984770 outputs bytewise with [R435](../r435/README.md)
references. Independent unique-key counts matched solve counts.
Raw rows give seed, source size (20000 broad or 5000 stress), pass,
prefix length, arm, elapsed ns and solves. Five shuffled passes,
scalar requests, one Xeon 8573C core 0, uncontrolled 2300 MHz
snapshot, GCC 14.2 -O3 -mavx2, double DP. Includes allocation,
zeroing where applicable, lookup, construction, validation, copying
and cache release. Empty application caches with warm allocator
and OS pages. Excludes shared input and output buffers, audit,
process startup, peak RSS, energy and execution of emitted schedules.
Secondary avoidable time adds 80 µs per expected excess probe
equivalent. Reused synthetic inputs and timing ranges support no
population or neural teacher speed claim.
