# R446 · Retained execution on fresh synthetic streams

[Protocol](../../research/R446.md) f70ca93 · [Collection](meta.json)
f2b10ee · [Analysis](summary.json) 8e3832e · [Timings](runs.jsonl)
**Local H09 PASS on both work measures.** At the assumed 80 µs,
P cost less on every one of 15 timing pairs across three groups.
Full savings were 0.0089–0.0720% in expectation and 0.0103–0.0652%
on realized tapes. CART served requests about four times faster.
All 960000 paired decisions had valid stopping certificates.

|First seed|Median P service ms|Median T service ms|Expected parity µs|Realized work saved per request, 95% CI|
|---|---:|---:|---:|---:|
|44601|505.69|122.70|45.10–61.70|0.02317–0.03557|
|44605|428.42|110.71|36.75–48.38|0.02062–0.03294|
|44609|542.46|128.30|42.25–74.76|0.02546–0.03789|

R445 predicted the sign at 80 µs. Its descriptive expected parity
range of 37.06–55.68 µs missed both extremes. In the slowest
expected comparison only 52.6 ms remained out of roughly 594 s.
No evidence of a twofold deployment speedup. Keep CART for cheap
probes. Next test whether selective exact computation on early-rate
bypass requests accounts for the CPU deficit, fixing the downstream
executor and measuring the regret penalty of replacing that path.


## Reproduction and scope

Run `bash scripts/replay_r446.sh /tmp/new-r446` or audit archived
data with `python scripts/check_r446.py results/r446`. R444
dependencies and data schema. Linux Xeon 8573C core 0, 2300 MHz
uncontrolled snapshot, GCC 14.2 C++17 -O3 -mavx2, Python 3.12.14,
NumPy 2.3.5. Double rates and byte actions. Scalar execution with
250 requests per pipe transfer. Use the R444 worker with R446_RETAIN
and --retain-four. The default remains one 80000-request stream.

Each NPZ starts at its filename seed and contains four consecutive
PCG64 R440 streams. Five shuffled timing pairs share those requests.
One offline build, restore and release per arm per pair. Includes
historical R419 CART training, local binary conversion or compressed
grid construction, schedule generation and threshold-two execution.
Excludes pipes, shared data creation, launch, independent audit and
power. The kernel peak field remains unreliable per R445.

P is R443 compressed DP with exact bypass. T is frozen CART. Check
every policy against direct quantized DP or independent Python
traversal, each trace against replay and each decision against
prefix evidence. Expected work uses R431 closed-form evaluation.
Realized work uses the trace count of probes plus rounds multiplied
by the third input coordinate divided by ten. Both are in probe
equivalents. Multiply by an assumed 80000 ns per equivalent, add
measured construction and service ns, and retain common work.
Parity price is extra P time in ns divided by equivalents saved.
Intervals cover the paired mean work difference T minus P within
each fit, conditional on iid requests. They exclude timing variation.
Repeated timings on the same inputs are dependent. Neither cost
measures external latency or establishes global H1–3.
