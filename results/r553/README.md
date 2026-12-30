# R553 · Stop merging once the winner is unique

**PASS for a 25% reduction in mean calls.** [Plan](../../research/R553.md)
fdb17752 · [driver](../../scripts/r553.py) 813e6b6f · [transcripts](runs.jsonl)
· [report](report.json) · [host](meta.json)

|Method|Mean calls|Mean distinct|Median|95th percentile|Maximum|
|---|---:|---:|---:|---:|---:|
|Complete merge|60.72|60.72|61|64|65|
|Scan until singleton|45.46|31.03|42|70|129|
|Balanced until singleton|23.46|23.46|22|34|60|
|Balanced with skips|22.83|22.50|23|29|35|

All four methods found the exact winner in 4096 fresh tasks.
The paired mean of 0.75 times scan calls minus balanced calls
was 10.635 (95% interval 10.514–10.755). The scan can ask the
same comparison again. R554 controls for this. There is no
posterior enumeration or neural inference. R552's lower bound
concerns a fixed bit budget. These are variable call counts for
concrete algorithms and are not a matching lower bound.

## Why the procedure works

The earliest remaining field must head one of eight chains.
Compare heads in a balanced tournament, then restrict the 64-bit
survivor set to candidates with the preferred sign if any survive.
This preserves exactly the candidates with the best prefix. Update
only the tournament path above the changed chain. A singleton wins
regardless of the remaining order. If all survivors agree at a
head, they also agree in every later subset. The skip variant
discards such heads without establishing their position.

For an independent sufficiency check, consider every rival of the
reported winner. Restrict the revealed precedence relation to the
fields where they differ, after taking transitive closure. Any
minimal differing field can be made first among them by scheduling
its predecessors first. If even one such field favors the rival,
the winner is not forced. Conversely, if all favor the winner,
that rival loses under every completion. All 16384 transcripts
passed this check, answer replay and comparison with signed
positional gold. The [startup failure](../r553-startup/README.md)
preceded data collection.

## Replay

    OPENBLAS_NUM_THREADS=1 python scripts/r553.py /tmp/new553
    OPENBLAS_NUM_THREADS=1 python scripts/check_r553.py results/r553

R551 generator with one hidden order per task. Python integer
masks, batch one, pinned CPU, unmanaged clock. Each task uses
one group. Call code is twice (24 times the first field ID plus
the second ID), plus one if the first field precedes the second.
Zero-based IDs. The used list records the processed prefix.
Job order rotates. Times in ns include mask preparation, local
answer simulation and logging. Summary counts give min, median,
95th percentile and max. Times give min, median and max. R540
Python dependencies, no native build required.
