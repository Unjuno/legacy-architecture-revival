# R391 · Conflicts before a path is complete

[Registration](../../research/R391.md) · [Workers](meta.json) · [Raw](tasks.jsonl.gz)
· [Audit and paired intervals](summary.json)

Run `bash scripts/replay_r391.sh /tmp/new-r391` from a full checkout.
Collection d80862f. Replay of the R390 synthetic 39001–3 panel.
B uses the R390 sorted prefix certificate. S always searches. H
retains B's decision on whether to search and changes only fallback
pruning. This isolates the same 36 difficult cases.

## Bound

For each partially assigned table, follow every observed word until
it ends or encounters its first unknown transition. Completed words
are grouped by endpoint. Group unfinished words by current state
(integer 0–4) and unread binary suffix (length 1–8, leading sentinel
bit preserves length). Each completion of the table forces one
prediction per group. If the integer weights for labels zero and one
sum to p and q respectively, every completion pays at least min(p,q).
Groups partition observations, so the minima add even if two groups
later merge. Only nonnegative weights are allowed. Each update replaces
one group's minimum. Reaching the exclusive cutoff safely prunes
the branch under R383 tie semantics. Per-search scratch has 2560
entries stamped by node number to avoid clearing at each visit.

## Results

|Policy|Searches|Nodes|Build ms|Native s|Worker peak KiB|
|---|---:|---:|---:|---:|---:|
|S always|384|2,048,104|1693.2|3.028|15876–16216|
|B certificate|36|489,365|472.3|1.760|15888–16216|
|H certificate and conflicts|36|118,377|177.8|1.449|15900–16236|

H saved 75.81% of B visits [72.38, 80.54]% and 17.66% of native
time [10.03, 24.28]%. Both PASS at the registered 97.5% intervals.
The observed 2.09x ratio versus S is descriptive. Peak grew 20 KiB.
All 3456 trials matched the ordered banks, traces, canonical tables,
costs and labels of the independently enumerated R390 reference.
All arms recovered 354/384 languages and 48774/49152 word labels.
The audit also regenerates noisy labels and verifies equivalence by
product traversal. No new generalization or teacher comparison.

Retrieval and question selection now take about 576 and 479 ms.
Validate on fresh graphs before adoption. Test a smaller scratch
layout with exact key checks, and compare directly with S under a
registered 2x threshold and peak constraint.

Linux Xeon Platinum 8573C CPU 0, uncontrolled 2300 MHz snapshot,
GCC 14.2 -O3 AVX2 POPCNT, integer costs and double vote mass,
one thread, batch one. Three shuffled repeats, 27 isolated workers.
Sum task medians plus median setup per seed. Stage medians need
not add. Includes simulated replies through 128 length-70 predictions.
Excludes fixtures, calibration, transport, compilation and audit.
No external waits, power or neural model. The 11-byte DFA is unchanged.
