# R519 · Compile a signed rule once, score many candidates

**PASS for the downstream conversion gate.** [Plan](../../research/R519.md)
9e199a87 · [code](../../scripts/nibbles_r519.hpp) and [driver](../../scripts/r519.py)
76cb288b · [blocks](blocks.jsonl) · [report](report.json) · [host](meta.json)

|Groups per acquisition|Binary32 direct / converted|Levels direct / converted|Switch direct / converted|
|---:|---:|---:|---:|
|1|1.143|1.172|1.052|
|2|1.148|1.157|1.366|
|4|1.402|1.536|1.788|
|8|1.487|1.755|2.155|

The primary eight-group binary32 ratio interval is 1.375–1.812,
above 1.25. Median wall time per acquisition including eight groups
fell from 3983 to 2480 ns. At two groups the lower rank exceeds
one for all three routes. At one, every interval includes one.
These secondary observations do not identify an exact break-even.
After applying the same conversion to both selectors the eight-group
binary32/levels ratio is only 1.186 (1.124–1.438). No system gate
passed. The switch uses different questions and has different quality.

## Mechanism

The R517 eight-byte rule scores a candidate by concatenating eight
agreement bits. Each input bit appears once, so toggling it toggles
one fixed output bit. Store the score at zero in the low table's
first slot and zero in the high table's first slot. Build each other
slot from the one with its lowest set bit removed, toggling that
bit's output position. XOR the two four-bit lookups. This requires
32 temporary bytes per acquired rule plus eight construction masks.
The conversion is timed for every acquisition. Persistent selector
payloads and R509 training costs are unchanged. The eight-group
binary32 median process peaks were 3084 and 3088 KiB respectively.

## Replay

Same R517 fixtures, all 512 graphs and eight candidate sizes.
Workloads use the first 1, 2, 4 or 8 groups of the same sequence.
Validate all 256 scores for each converted rule, compare warmup
rule, question and winner bytes against Python tuples, then verify
timed sums. These checks are outside timing. Single pinned Xeon
8573C CPU 0 at reported unmanaged 2300 MHz, GCC 14.2. Batch one
acquisition. One new process per job, four passes after warmup,
21 shuffled blocks. Ratios are paired medians. Arrays give min,
ranks 6, 11, 16 and max. Job keys encode mode (0 direct, 1 tables),
selector and reuse. Values give ns, process peak KiB and winner sum.
Host noise and repeated synthetic fixtures limit interpretation.

    g++ -O3 -ffp-contract=off -mpopcnt -std=c++17 -Wall -Wextra -Werror -DR516 scripts/r517.cpp -o /tmp/r519-base
    g++ -O3 -ffp-contract=off -mpopcnt -std=c++17 -Wall -Wextra -Werror -DR516 -DR519 scripts/r517.cpp -o /tmp/r519-table
    python -S scripts/r519.py /tmp/new519 /tmp/r519-base /tmp/r519-table
    python -S scripts/audit_r520.py 519
