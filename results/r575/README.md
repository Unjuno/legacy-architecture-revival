# R575–577 · Scaling prefix decisions

[Previous task](../r573/README.md), [scaling](../../research/R575.md),
[early termination](../../research/R576.md), [confirmation](../../research/R577.md).
Each input contains eight distinct words sampled in random order.
Each chain fixes the internal order of two fields. Interleave
chains uniformly by shuffling pairs of chain IDs. Use 90 distinct
orders for a group, rebuilding for the next group. Policies see
only the candidate list, chains and comparison replies. No order
table or learned model. Exactness checks use hidden ranks offline.

## R575 · PASS against vote recomputation

Mean milliseconds per build and 90 decisions. Expanded nodes
include leaves. Pending states are unvisited children after 90
decisions. Counts are means over 64 groups per width.

|Chains|Recompute|Lazy|Cached scan|Lazy calls per decision|Scan calls|Expanded|Pending|
|---|---:|---:|---:|---:|---:|---:|---:|
|4|4.79|0.33|0.97|2.82|6.06|19.0|1.8|
|6|17.92|1.38|1.62|5.45|9.98|81.3|25.6|
|8|56.76|6.86|2.41|9.07|14.08|264.2|149.6|

At eight chains the 95% interval for half recomputation minus
lazy time was 17.39 to 25.65 ms. Every question matched. Yet
scan was faster at this width. The number of expanded nodes
rose about fourteenfold from four to eight chains. A binary tree
with I internal nodes and L visited leaves has I+1−L pending
children, since each expansion of an internal node adds one
open slot and each leaf consumes one. Peak RSS across all
R575 workers ranged from 64,968 to 65,044 KiB. Imports, resident
data and traces mask the incremental tree footprint. This gives
no evidence for constant memory or a general scaling law.

## R576 · UNCERTAIN

At eight chains, pruning all universally dominated words before
taking the first dispute reduced the mean from 8.12 to 5.20 ms,
adding 1.12 questions. The 97.5% intervals were −2.10 to 4.69 ms
for the 20% time margin and 0.53 to 1.71 extra questions. Only
four paired blocks. The exploratory streaming duel compared the
current survivor to the next word until a dispute appeared,
retaining both and all unprocessed words. Its mean was 2.60 ms
and 10.76 questions vs 2.97 ms and 13.92 for cached scan.
This motivated R577 on unseen groups.

## R577 · UNCERTAIN

On 256 new groups, scan took 2.792 ms and duel 2.426 ms.
Medians were closer (2.410 vs 2.375 ms). One scan took 62.23 ms
and remains included. The 97.5% interval for 0.95 times scan
minus duel was −0.487 to 0.938 ms, insufficient to confirm a
5% saving. Questions saved per decision were 3.06 [2.65, 3.47],
clearing the two-question target. Voting needed only 8.89
questions vs duel's 11.04 but took 6.300 ms. Equating costs at
the means gives roughly 20 μs added serial delay per answer
for parity between voting and duel (3.874 ms divided by
90 × 2.15). This is a sensitivity estimate, not service data.
Test the comparison again with symmetric prefix caching for
the scan, repeated timings and explicit memory attribution.

## Replay

Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, Linux fork, one
pinned CPU, batch one group. One worker per seed, width and
method. Paired seed mean t intervals, randomized worker order,
one timing per group including query logging and three node
counter samples for lazy methods. No IO or audit inside timing.
RSS is worker VmHWM before and after 16 groups, prior to JSON
serialization. Different parent footprints prevent cross-run
memory comparisons. No energy, teacher or neural controls.
See meta.json, report.json and width-seed-method files per run.
Times in ns, range arrays give min, median, max. Each transcript
stores the selected word and twice the row-major field pair
index plus the answer bit. Regenerate inputs with the run's
draw function. Node counters are checked against unique prefixes
at 1, 10 and 90 decisions. Audits compare every reply with ranks,
score words independently and close the answered relations to
verify logical sufficiency (51,840, 23,040 and 69,120 transcripts).

R574 replay passed before scaling and after restoring its
fixed-width order generator. The initial width edit accidentally
introduced an undefined variable in R572.orders, corrected in
the following commit. R575 uses its own dataset generator.

```sh
export OPENBLAS_NUM_THREADS=1
python scripts/r575.py /tmp/new575
python scripts/check_r575.py /tmp/new575
python scripts/r576.py /tmp/new576
python scripts/r576.py /tmp/new576 check
python scripts/r577.py /tmp/new577
python scripts/r577.py /tmp/new577 check
```
