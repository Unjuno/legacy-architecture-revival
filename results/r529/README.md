# R529 · Shared graph processing improves both selectors

**PASS for the local 1.25× threshold.** [Plan](../../research/R529.md)
ac7c94b2 · [implementation](../../scripts/graph_r529.hpp) 4d303e04 ·
[raw](blocks.jsonl) · [summary](report.json) · [host](meta.json).

|Selector|Original ns|Masked rows ns|Paired original/changed median (ranks 6–16)|
|---|---:|---:|---:|
|Binary32 MLP|1914|1277|1.486 (1.388–1.584)|
|Integer levels|1783|1193|1.421 (1.298–1.775)|

[R528 conventions](../r528/README.md), one group of 64, mask winner
in every job. Job suffix mask retains original graph code and rows
enables R529. Against the equally optimized MLP the integer selector
gave 1.140 (0.911–1.266). Changing both graph code and selector gave
1.636 (1.491–1.858). Neither comparison supports twofold acceleration.

A row is an integer in [0,255]. At pivot i, each row with bit i set
receives all successors of i by bitwise union. Negating the extracted
bit yields all ones or zero, selecting the pivot row without an
explicit conditional. The pivot cannot change by union with itself.
Transpose gathers each column by shifts. This preserves the same
closure algorithm and removes conditional source branches in both
passes. No profiling isolates branch prediction from vectorization
or layout. Independent worklist traversal and transpose tests passed
on 100000 seeded directed graphs including cycles. Both selectors
replayed the original questions, rules and winners.

Use this shared improvement in future controls. Next compare
incrementally adding the revealed edge to the existing closure
against recomputing it, holding both selectors and input fixed.
This is a synthetic implementation result. H1, H2 and H3 remain
unresolved by these timings.

    bash scripts/build_r529.sh /tmp/b529
    python -S scripts/r528.py /tmp/new529 /tmp/b529 rows
    python -S scripts/check_r528.py
