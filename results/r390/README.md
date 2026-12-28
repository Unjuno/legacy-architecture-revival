# R390 · Safe fallback preserves every table but misses 2x

[Protocol](../../research/R390.md) · [Workers](meta.json) · [Raw](tasks.jsonl.gz)
· [Bounds](bounds.jsonl) · [Audit](audit.json) · [Timing](summary.json)

Run `bash scripts/replay_r390.sh /tmp/new-r390` from a full checkout.
Collection a86b8fe. Fresh synthetic seeds 39001–3 ×128 after excluding
89,741 prior graphs. Scalar audit checks disjointness against R381,
R385, R388 and R389. Earlier exclusions rely on generation.

## Certificate

The bank contains the first 1024 minimal five-state binary tables
in ascending unweighted mismatch count on the initial 36 replies.
Let d be the last row's count (integer 0 through 36). Every omitted
table makes at least d errors there. Sort the 36 positive integer
observation weights and sum the cheapest d for H. S uses d times
the lowest length weight. Both lower-bound the full 48-reply loss
of any omitted table because subsequent errors cannot subtract cost.
For d zero the bound is zero and search runs. Only a strict excess
over the bank minimum permits returning the lexicographically first
bank minimizer. Equality leaves possible external ties and runs B,
the R383 verified exact solver. This proves preservation of the
solver's objective and tie order under the retrieval assumption.
It does not prove identification of the generating language.

|Policy|Skipped /384|Nodes|Build s|Native s|Peak KiB|
|---|---:|---:|---:|---:|---:|
|B always search|0|2,048,104|1.692|3.027|15876–16208|
|S minimum weight|346|518,359|0.575|2.095|15876–16208|
|H sorted weights|348|489,365|0.617|2.243|15864–16208|

Equivalence PASS. Independent R177 exhaustive enumeration reconstructed
all 384 ordered banks and global canonical optima. Across all 3456
runs the traces, losses, tables and predictions matched. Each policy
recovered 354 languages and 48774/49152 long-word labels. Both bounds
hit equality twice. Each uses the same 13,505,068-byte index and
11-byte output table.

H saved 25.90% [14.52, 36.97]% native time, FAIL at 50%. The 36
fallback tasks (9.4%) retained 23.9% of baseline nodes. H certified
only two additional cases versus S. S was faster here, but identical
retrieval and selection code also differed materially across timings.
The paired 95% interval conditions on the host and median setups.
Avoid inferring a stable S/H ordering. Next test a lower bound on
omitted tables using actual per-state weighted conflicts during
retrieval. Charge the added work on every task.

Linux Xeon Platinum 8573C CPU 0, uncontrolled 2300 MHz snapshot,
GCC 14.2 -O3 AVX2 POPCNT, integer costs, double mass conversion,
one thread, batch one. Three shuffled repeats, 27 workers. Sum
task medians plus one median index setup per seed. Stage medians
need not add. Includes simulated responses through 128 predictions
of length 70. Excludes fixtures, calibration, transport, compilation
and audit. No external waits, power or neural teacher comparison.
