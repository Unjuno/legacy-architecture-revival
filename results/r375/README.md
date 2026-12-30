# R375 · Measuring the cost of waiting for answers

[Registration](../../research/R375.md) · [Raw calls and predictions](tasks.jsonl.gz)
· [Host and setup](meta.json) · [Timings and intervals](summary.json)

Run `bash scripts/replay_r375.sh /tmp/new-r375` from a full checkout
with [R374](../r374/README.md) data and dependencies. Collection
90d4251, Xeon 8573C CPU 0, 2300 MHz snapshot, uncontrolled frequency,
one BLAS/OpenMP thread. GCC 14.2 -O3, AVX2/POPCNT selection,
integer scores with double exponential before rounding. R367 runs
in-process through a separate shared library. Both paths deliver
one prefix of 36. A then sends twelve individual queries. M sends
two groups of six. The Python simulator sleeps once per nonzero-delay
request and answers all words in that request sequentially. Each
group is fully chosen before the callback. No network or model calls.

Sample four tasks per calibration cohort from R374, 96 total across
three seeds. Three shuffled complete repeats per task. Take per-task
median wall time, sum and charge setup and 24 calibrations once
per 96 tasks. Include query construction, simulator, retrieval,
weighting, solver and 128 scalar predictions. Exclude compilation,
imports, archive and test generation, and correctness checks. Peak
RAM and energy unmeasured. Timing summaries use ns in JSON.

|Requested µs/round|Median actual wait µs A/M|A ms/task|M ms/task|Savings % [98.4% interval]|Target|Decision|
|---:|---:|---:|---:|---|---:|---|
|0|0.09 / 0.23|18.225|18.777|−3.03 [−10.06,3.62]|—|Descriptive|
|110|180 / 189|20.644|19.352|6.26 [−0.18,12.41]|>0%|UNCERTAIN|
|350|426 / 431|24.224|20.465|15.52 [9.08,21.92]|≥10%|UNCERTAIN|
|3000|3090 / 3092|59.020|28.362|51.94 [48.29,55.33]|≥50%|UNCERTAIN|

The 3 ms point ratio is 2.08×, with interval approximately
1.93–2.24× by monotone conversion. All three intervals cross
their registered targets. R374 point scenarios predicted crossovers
at 108, 341 and 2996 µs respectively. Sleep overshoot, a changed
solver interface and sampling variation prevent locating an exact
crossover. One A sleep reached 115.85 ms. No samples were trimmed.
Intervals resample cohorts within seeds, conditional on this host.

Audit matched R374 question and answer sequences, costs, 11-byte
tables and labels in all 2304 trials. It independently checked 192
language products and 24576 predictions. The sampled R374 targets
gave A 90/96 exact and 99.699% word accuracy, M 85/96 and 99.080%.
These are reused outcomes. The time gain comes from fewer waits
during knowledge acquisition. It says nothing about faster deployed
DFA inference or meeting the teacher target. Keep A for local use.
Test the latency margin and quality jointly on unseen graphs with
a fixed, independently chosen delay before adopting M.
