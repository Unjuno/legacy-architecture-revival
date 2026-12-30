# R288 · Moving the repetition loop changes the measured speedup

**Dispatch saving UNCERTAIN, twofold throughput UNCERTAIN.** For
the same X table, moving 16 repeats from Python to C reduced mean
time per batch from 3.258 to 2.460 µs (24.5%). All three intervals
support a reduction. The third does not establish the required 10%.
Against the fastest teacher in each block, pooled speedup moved
from 1.759× to 2.051×. Native runs reached 1.990× and 2.108×.
Every native time ratio interval includes 0.5. H1–3 NOT_RUN.

|Block|X C / X Python [98.75%]|X C / fastest C teacher [98.75%]|C duplicate / X|
|---|---|---|---:|
|38701|0.721 [0.623,0.836]|0.478 [0.413,0.557]|1.010|
|38702|0.750 [0.642,0.874]|0.478 [0.419,0.557]|1.055|
|38703|0.793 [0.674,0.928]|0.506 [0.431,0.599]|0.932|

|Route|Python loop µs / 64|C loop µs / 64|
|---|---:|---:|
|B scalar teacher G|8.901|8.226|
|B grouped teacher J|5.731|5.090|
|X scalar teacher g|10.180|9.186|
|X grouped teacher j|6.239|5.262|
|B compiled c|3.322|2.543|
|X compiled w|3.258|2.460|
|X identical repeat z|3.378|2.452|

B uses equal weighting and X uses likelihood weighting during query
selection. Both grouped teachers got faster too. B grouped was fastest
in every Python block and in native blocks one and three. X grouped
won native block two. The same byte-indexed kernel executes both
students. The observed differences include host and cache variation.
All six duplicate point ratios were inside the prespecified tolerance.

## Interpretation

The C loop still crosses the Python boundary once per 16 calls.
The contrast includes loop overhead and argument conversion. Both
paths validate and classify ASCII words and write all 1024 output
bytes, with setup of output pointers and correctness checks outside
the timer. These are repeated resident requests on identical data.
There is no evidence here for doubling single-request speed or for
a new architecture advantage. Test 16 distinct requests next with
input packing charged and matched teacher and student streams.

## Reproduction

Run `bash scripts/replay_r288.sh /tmp/new-r288` with assertions enabled.
[Protocol 35f0236](../../research/R288.md) · runner 5b9b0e7 ·
[host](meta.json) · [inputs](../r287/inputs.jsonl) · [run 0](run0.jsonl)
· [run 1](run1.jsonl) · [summary](summary.json).

2304 fixed R287 tasks, two pinned processes in sequence, uncontrolled
clock, GCC -O3 without link-time optimization. The C wrapper and
classifier use separate translation units. Every recorded sample
stores boundary P or C, route and elapsed ns for 16 batches of 64
length-70 words. Seven cyclic positions per task, first boundary
alternating by task, rotation and run. Both processes use integer
classification. Paired task bootstrap within each block, 10000 draws
seeded by block, fastest teacher reselected in every draw. No new
fitting, energy or peak measurements. See R286 for construction costs.
All 5616 vote and 26 rejection cases passed. The runner checked every
output against archived labels. Independent summation verified 451584
group timings, order, duplicate ratios and aggregate speeds. The
summary reproduced byte for byte.
