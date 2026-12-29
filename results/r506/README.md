# R506 · Native selector speed does not transfer fully downstream

**PASS for native selection against exact DP only.** [Plan](../../research/R506.md)
2f729991 · [native](../../scripts/r505.cpp) and [driver](../../scripts/r505.py)
dd075aa0 · [measurements](raw.txt) · [summary](report.json) · [host](meta.json)

|Method|Winner %|Selector µs|Selection through 64 winners µs|
|---|---:|---:|---:|
|Exact DP|82.849|4.238|13.410|
|Closest balance|82.974|0.459|5.819|
|MLP proposal|83.449|1.685|5.942|

Native DP/MLP selection median ratio 3.322 (2.261–3.900), reversing
the Python result. Through downstream execution the ratio drops to
1.874 (1.402–2.113). Closest balance/MLP ratios were 0.386 for
selection and 0.985 (0.743–1.119) through service. Ratios are paired,
not ratios of medians. No reliable end-to-end doubling, teacher
comparison or advantage over the cheap rule. The DP scans all 256
mask indices, unlike Python's reachable-state traversal. Both compute
the same choices. Backend and algorithm implementation effects remain
entangled. No RAM or energy claim.

After rounding to 10 decimal places before selection, nine choices across five graphs
changed (see report). Native choices and winner
counts agreed with stabilized Python on all 512 graphs for both
controls and all fits. This reuses R504, with no new quality test.
Service includes synthetic answer lookup, closure, order construction
and 64 candidate group decisions. Inputs, models and truth are
resident. No real answer delay or serialization. Upstream training
costs are in R504. Next test whether targeting downstream utility
directly beats cheap balance in fresh graphs at comparable cost.

GCC 14.2, double, one CPU, Xeon 8573C reported 2300 MHz unmanaged.
Raw columns are seed, job, arm, elapsed ns for 512 tasks and sum of
indices or correct winners. Jobs 0–2 select DP, cheap, learned and
3–5 add service. Arms 2–4 cycle fits. Seed 50500 warms up. Summary
arrays give min, rank 6, median, rank 16, max over 21 blocks.
Ratios compare DP then cheap to learned for each scope. Intervals
describe host variation conditional on the reused workload.

    g++ -O3 -std=c++17 -Wall -Wextra -Werror scripts/r505.cpp -o /tmp/r505
    OPENBLAS_NUM_THREADS=1 python scripts/r505.py /tmp/new506 /tmp/r505 stable
