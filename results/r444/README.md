# R444 · Fresh streams weaken the compression result

[Registration](../../research/R444.md) cb2f9c8 · [Collection](meta.json)
cb51120 · [Trials](runs.jsonl) · [Analysis](summary.json)

Both H09 local gates **UNCERTAIN**. For 80000 synthetic requests
the frozen R419 CART T took 28–31 ms to serve vs 111–116 ms for
R443 packed DP P. P reduced expected excess work enough to recover
build and service overhead in two streams at an assumed external
80 µs per probe equivalent. Stream 44401 had the highest median
P build time (196 ms) and missed even parity. This limits the R443
mixed result. Input draws, timing and deployment path all changed.

|Seed|P build + serve ms|T build + serve ms|P avoidable ms|T avoidable ms|Avoidable saving|Full saving|
|---|---:|---:|---:|---:|---:|---:|
|44401|315.71|120.22|329.75|327.91|−0.56%|−0.00124%|
|44402|305.02|127.30|319.32|342.37|6.73%|0.01549%|
|44403|285.79|112.70|299.62|330.56|9.36%|0.02080%|

Medians of paired sums. Avoidable adds expected excess over the
Bellman optimum. Full restores common expected work. Neither measures
external latency. Same 80-step threshold-two executor and tapes.
No generator calls during trace execution. P uses online DP on
4686–4771 requests. T generates a schedule by tree traversal for
every request. No general teacher comparison or global H1–3 result.

Linux VmHWM was 2052 KiB P and 2048 T. **All 30** readings fell
below smaps_rollup live RSS (2096–2100 P and 2152–2156 T).
Live private dirty memory was 600–604 vs 652–656 KiB. Smaller live
footprint does not establish a smaller peak. Next test page-level
resident accounting at explicit allocation and bypass checkpoints
and report sampled maxima separately from kernel peaks.

## Replay and data

Run `bash scripts/replay_r444.sh /tmp/fresh-r444` from the root
with the R443 dependencies on Linux. Xeon 8573C core 0, uncontrolled
2300 MHz snapshot, GCC 14.2 C++17 -O3 -mavx2, double rates, byte
actions, scalar execution. A separate process per arm reads blocks
of 250 for transport. Timed service includes buffers, binary restore,
schedule construction, checks in the native path, execution and model
release. Excludes process launch, pipes, shared data creation and
external audit. Build includes binary write without durability sync.
T adds R419 teacher, fit and packing times to local text conversion.
Offline workspace and training are outside deployment RAM.

Each JSON line starts with seed, repeat and arm. Lowercase builders
give build ns and VmHWM KiB. Uppercase workers give setup ns, online
ns, DP calls, RSS, private dirty and VmHWM in KiB. A is a separate
audit process after repeat 4. Summary triples give min, median, max.
NPZ stores inputs, packed tapes, optimal values, policies, traces
and per-request expected excess. Check P against direct quantized
DP and T against Python traversal, replay traces independently and
check nonnegative expected regret within tolerance. Binary files
are final native snapshots, regenerated locally for replay.

[Repeat](repeat/summary.json) b53dd62 reproduced all NPZ arrays
exactly. Its avoidable savings were 10.17%, 15.33%, 11.73% and
all 30 peak readings were again inconsistent. Identical requests
and policies with a different timing verdict leave the primary
cost gate uncertain. The repeat adds no independent streams.
