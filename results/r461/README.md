# R461 · Matched lifetimes for fused leaf selection

[Protocol](../../research/R461.md) e3f939f · [Collection](meta.json)
3f51998 · [Analysis](summary.json) 3bfdfa0 · [Log](runs.jsonl)

**160000 requests is the first tested lifetime with positive
savings on both metrics.** At 80000 neither interval excludes zero.
The exact crossing remains unknown. At 320000 the median fractional
saving based on observed work was only 0.00625%. These are small
modeled gains under the 40 µs assumption.

|Requests|Expected savings ms [interval]|Positive units|Observed-work savings ms [interval]|Positive units|
|---|---:|---:|---:|---:|
|80000|−0.03 [−1.91, 1.77]|12/24|−1.67 [−4.93, 1.47]|12/24|
|160000|7.36 [4.41, 10.51]|23/24|6.35 [1.72, 10.53]|18/24|
|320000|20.63 [15.64, 25.59]|24/24|18.08 [10.54, 25.22]|23/24|
|320000 minus 80000|20.66 [15.81, 25.46]|24/24|19.75 [12.45, 27.16]|22/24|

Local H09 UNCERTAIN for both 80000 contrasts and PASS for the
remaining six. Positive means U saves time. At 320000 requests
the median of group median service times was 125.60 ms A and
123.80 ms U. No twofold inference improvement. All 432 process
runs passed the output checks. At 160000 requests six units did
not recover the extra cost on observed work. For a decision about
reuse, next test the 160000 setting on independent fits with
different low-rate traffic shares and a frozen selector.

## Replay and scope

Run `bash scripts/replay_r461.sh /tmp/new-r461` with R460
dependencies. To recompute statistics alone, copy runs.jsonl to a
fresh directory and run `python scripts/report_r461.py DIR`.
Pinned Xeon 8573C core 0, uncontrolled 2300 MHz snapshot, GCC 14.2
C++17 -O3 -mavx2 -ffp-contract=off, Python 3.12.14, NumPy 2.3.5.
Double rates and byte schedules. Scalar execution in transport
groups of 250. R461_PREFIX enables a runtime length argument and
leaves previous worker defaults intact.

Each of the 24 R460 assets (46001–24) uses the same ordered
320000 requests as in R460. A retains rounded schedules, U pays
for the R459 selector. Only the early-rate <=3% branch differs.
We stop after one, two or four R440 streams, with one binary
restore and one release per process. Three randomized passes
per asset. Log rows contain asset seed, repeat, stream count,
arm, restore ns, online ns including release, bypass count,
R444 memory fields and SHA-256 over all policies and traces.
Verify prefix digests during collection, full digests against
R460 and repeated digests during analysis.

Charge R460 construction, selection and conversion once per
alternative per horizon, using the same recorded times by repeat.
Only service is retimed. Exclude audit, process launch, shared
input generation and temporary file transport. Unlike R460, the
harness uses files instead of pipes. Compare lengths within R461.
Observed work uses R460 trace probes plus rounds times the third
coordinate divided by ten. Expected work uses R460 per-request
scores. Verify full work totals and previous CPU accounting.
External latency is modeled at 40000 ns per equivalent.

Summary times are ns. Within each asset take the median of paired
A minus U totals per horizon. Change is the last median minus
the first. Resample 24 units jointly 20000 times, PCG64 46199,
two-sided 99.375% percentile intervals targeting family 95% over
eight contrasts. These reused synthetic draws are dependent across
horizons. No new training evidence, peak memory test, or general
speed claim. Longer prefixes change the mix of individual requests.
