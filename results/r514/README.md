# R514 · In-place execution of shared levels

**Functional PASS, resource FAIL.** [Plan](../../research/R514.md)
25acecfb · [decoder](../../scripts/levels_r514.hpp) cc5865ea ·
[blocks](blocks.jsonl) · [summary](report.json) · [host](meta.json)

All 16632 reachable level entries and 12288 R509 decisions matched.
The compact selector reads the R513 bitmap, counts preceding mask
bits since the last checkpoint and extracts a seven-bit level.
The heap buffer has exactly the file length. The only binomial aid
is 12 × 6 uint16 values. R513 includes this 144-byte allowance.

|Selector|Median ns|Median process peak KiB|
|---|---:|---:|
|MLP|1681|1796|
|Shared levels|1340|1800|
|Frozen switch|367|1784|

Paired MLP/levels ratio 1.230 (rank interval 1.120–1.363).
Smaller parameters did not deliver lower process high water. The
4 KiB excess is page-scale and does not identify its cause.
See [R515](../r515/README.md) for the hardware count control.

Same R510 workload, single pinned core, unmanaged reported 2300 MHz,
double MLP and integer lookup. Each fresh process validates every
choice then times four passes over 512 graphs × eight sizes, one
request at a time. Jobs 0–2 follow table order. Values are elapsed
ns, peak KiB and index sum. Blocks 51401–51421 cycle fits. Ratio
arrays give min, ranks 6, 11, 16 and max. Conditional timing only,
excluding model loading, question answering, rule rebuild and use.

    g++ -O3 -std=c++17 -Wall -Wextra -Werror -DR514 scripts/r510.cpp -o /tmp/r514
    python scripts/r514.py /tmp/new514 /tmp/r514
