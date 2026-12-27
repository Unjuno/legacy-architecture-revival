# R361 · Exact deferral of likelihood vote computation

[Registration](../../research/R361.md) · [Raw logs](tasks.jsonl.gz)
· [Host](meta.json) · [Estimates](summary.json)

Run `bash scripts/replay_r361.sh /tmp/new-r361` from a full checkout
with predecessor archives, Linux AVX2/POPCNT, GCC/G++, Python, NumPy,
SciPy and scikit-learn. Collection revision a797dd9. One pinned CPU,
2300 MHz snapshot, uncontrolled frequency, single BLAS/OpenMP thread.

C is the ordinary calibrated R350 voter. A computes all predictions
for R360 likelihood voting. L defers prediction rows until a candidate
has positive mass. All three consume the same ordinary 1024-entry bank.
Synthetic minimal binary five-state graphs, seeds 36101–3, 256 per seed.
H64 calibration uses 64 independent simulated flips per length per
16 graphs. Errors occur with probability 1% through length six, 9%
above. Each path uses 36 initial and 12 adaptive answers followed by
128 fresh length-70 strings, executed by an 11-byte integer table.

## Why the votes match

Each candidate's integer cost sums nonnegative mismatch weights over
observed replies. Its partial sum is a lower bound. The bank is sorted
by initial mismatch count, so that count times the smallest weight
also bounds the entire remaining suffix from below. At each question,
the first machine is scored completely, yielding an upper bound on the
minimum. A candidate more than 7624 units above that bound has rounded
mass zero because 1024 exp(−7.625) is below 0.5. Skipping it cannot
change the minimum. The bound only decreases during that scan.
At the next question the best cost can increase, so deferred machines
are reconsidered with their original partial sums and cursors.
Positive-mass candidates have exact costs and use the same integer
votes and tie order as A. Induction gives identical questions under
coupled replies. R348 independently selects the winner after reply 48.

## Accounting and checks

Times in ns, one randomized arm order per task. Totals include setup
once, calibration per group, common prefix, retrieval, question
selection including replies, final selection and execution. Shared
work is charged in full to each arm. Local times omit setup and
calibration. Excludes compilation, archived regression run, I/O,
reference labels and audit. The dense routine also returns an unused
intermediate winner. L reserves storage for 1024 rows regardless of
how many rows it fills. No peak RAM, energy or teacher comparison.
Intervals resample cohorts, not independent hardware sessions.

A and L matched traces, machines and labels on 768 archived and
768 fresh tasks. Independent checks passed three scalar banks, 48
calibrations, 27648 adaptive selections, 2304 products and 294912
labels, including the number of distinct positive-mass rows.

|Path|Exact / 768|Word %|Adaptive s|Total s|
|---|---:|---:|---:|---:|
|C|701|99.054|0.432|6.666|
|A|721|99.456|1.171|7.511|
|L|721|99.456|0.867|7.098|

- Acquisition A/L 1.351× [1.212, 1.504], FAIL at 2×.
- Charged A/L 1.058× [1.041, 1.075], UNCERTAIN at 1.05×.
- Exact A−C +2.60 points [0.91, 4.43], UNCERTAIN at +1 point.
  There were 24 gains and four losses. All intervals are 99%.

L filled 378.1 prediction rows on average. In an [exploratory
breakdown](density.json), the 384 tasks filling at most 256 rows
had a 2.23× acquisition ratio. The 157 filling more than 768 had
a 0.91× ratio. The final count is unavailable before acquisition,
so this cannot serve as an online routing rule. Next test whether
the prefix mismatch histogram predicts which routine to use.
Retain L for likelihood voting on this mix. C remains cheapest.
No project H1–H3 conclusion.
