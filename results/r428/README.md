# R428 · Full exact persistence and the cost denominator

[Registration](../../research/R428.md) 2967f84 · Collection dd05ddd
· [Host](meta.json) · [Timings](runs.jsonl) · [Analysis](summary.json)
· [Repeat](repeat_summary.json) · [Full scenario](total.json)

Run `bash scripts/replay_r428.sh /tmp/new-r428` then
`python scripts/r428_total.py /tmp/new-r428` with R427 dependencies
including scikit-learn 1.8.0. The second command is a post hoc
denominator check. The original R427 summary reproduced unchanged.

## Eight sessions, 160000 requests per block

F builds all 35700 exact schedules once. L fills the same array
on demand and persists it after misses. Neither loads a tree during
service. P uses L on the first 3060 specs (early rate <=3%) and
generates other schedules with R419 CART. T always generates.
Reported CPU wall times in ms include construction and execution.

|Seed|L unique rows|L|F|P|T|P avoidable saving|P total saving|
|---|---:|---:|---:|---:|---:|---:|---:|
|42701|31665|554.11|552.03|201.76|150.39|21.47%|0.0390%|
|42702|31608|518.96|542.05|203.14|158.15|15.71%|0.0268%|
|42703|31644|535.02|559.95|199.23|144.68|19.49%|0.0344%|

**Local H09 P PASS, T FAIL** vs the faster exact arm per block.
R425 pricing adds 80 µs per expected excess probe equivalent to CPU
time. T saved −8.60% to 1.25% of avoidable cost. P kept mean relative
expected excess at 0.092–0.094%. The same-host repeat gave P savings
of 16.58–18.79% and the same decisions. E (prebuilt prefix) and C
(reset prefix) are descriptive in the summary. P has no demonstrated
advantage over E.

L eventually computes almost every nontraining row and repeatedly
writes 5640600 bytes. P writes 483480 bytes per dirty session.
T saves CPU but pays for more expected observations. Holding CPU
fixed, divide CPU savings by extra expected equivalents to obtain
parity with the best exact control at 108–121 µs for P and 71–81 µs
for T. Higher prices favor exact computation. At the assumed price,
restoring the common exact operating baseline gives roughly 303–304
seconds per block and only 82–119 ms saved by P. These projections
assume serial additive costs. No external latency was measured.
Test narrower recurring workloads next, where L can avoid most DP.

## Audit

[Same workloads and fields as R427](../r427/README.md), adding X
for exact traces. Each collection checked 14400000 schedules against
R420. Independent prefix sums verified traces, set differences checked
all cache misses, and the repeat matched all NPZ arrays. R427 inputs
and shared traces also matched. Five shuffled trajectory passes,
median cumulative times, one Xeon 8573C core 0, uncontrolled 2300 MHz
snapshot, GCC 14.2 -O3 -mavx2, scalar requests and double DP. Warm
files, close without durability sync. Generated arms pay historical
R419 training and local tree conversion/write once. All arms pay
session setup, lookup or generation, validation, fixed execution and
applicable persistence. Shared input generation, audit, process launch,
peak RAM, cold disk and energy excluded. Three coupled synthetic
blocks provide descriptive ranges only. No H1/H2/H3 decision.
