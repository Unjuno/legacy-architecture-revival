# R393 · Reuse retrieval counts before expanding votes

[Registration](../../research/R393.md) · [Workers](meta.json) · [Raw](tasks.jsonl.gz)
· [Audit and intervals](summary.json)

Run `bash scripts/replay_r393.sh /tmp/new-r393` from a full checkout.
Collection b34a6d5. Reuses the R392 synthetic panel (39201–3).
B retains compact fallback. S reuses the integer mismatch count
stored in each bank row. For the first 36 observations, multiply
this count by the most frequent integer weight. For each mismatching
observation with a different weight, add its weight minus the base.
Every mismatch then contributes exactly its assigned weight. Negative
corrections require finishing the correction loop before pruning.
Only 36 correction indices and nine frequency counters are needed.

H also computes all 511 binary word votes using sibling pairs.
In one-based heap order, children of state index q occupy positions
2q and 2q+1. Byte shuffles map 16 parent states to 32 child states
in two interleaved vectors. The local buffer holds 512 state bytes
and a 16-byte lookup. This is a CPU implementation optimization.

|Policy|Selection ms|Native s|Worker peak KiB|
|---|---:|---:|---:|
|B original|390.3|1.312|16076–16252|
|S reuse|337.1|1.256|16048–16232|
|H reuse and SIMD|281.1|1.204|16068–16256|

S saved 13.62% [10.59, 16.57]% of B selection time, PASS at 5%.
H saved 8.23% [5.13, 11.27]% of B total time, UNCERTAIN at 10%.
Central 97.5% intervals. H maximum peak was 4 KiB higher. No stable
memory ordering inferred. The independent vote audit checked 393216
bank rows including padding. All 3456 trials matched R392 ordered
banks, questions, costs, models, visits, leaves and predictions.
350/384 exact languages and 48713/49152 correct long-word labels.
No new generalization or teacher claim. Retrieval still took 521 ms
for H. Next isolate a faster retrieval scan with the same bank order.

Linux Xeon Platinum 8573C CPU 0, uncontrolled 2300 MHz snapshot,
GCC 14.2 -O3 AVX2 POPCNT, integer costs and double vote mass,
one thread, batch one. Three shuffled repeats, 27 workers. Sum
task medians plus median setup per seed. Includes simulated replies
through 128 length-70 predictions. Excludes fixtures, calibration,
transport, compilation and audit. No external waits or power data.
