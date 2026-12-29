# R522 · Wider signed priority rules

**UNCERTAIN** at the joint twofold gate. [Plan](../../research/R522.md)
f9d294f6 · [implementation](../../scripts/r522.cpp) f6c3a981 ·
[raw](blocks.jsonl) · [summary](report.json) · [host](meta.json)

|Fields|Table bytes|Early exit / table, independent|Shared upper half|
|---:|---:|---:|---:|
|8|32|6.51|9.01|
|16|128|5.17 (4.38–6.12)|6.03|
|32|512|3.80 (3.41–4.28)|7.05|
|64|2048|2.05 (1.73–2.46)|5.47|

Eight groups of 64 candidates including conversion. Each table
contains one row of 16 unsigned scores per four input bits. XOR
the partial scores, with the negative-direction constant included
in the first row. With w fields this uses w²/2 bytes, plus w bytes
of rule and w²/8 temporary toggle bytes. The early tournament
compares the incumbent with each candidate until the first differing
priority field. It often inspects few fields on independent draws.
With an identical high-priority half every comparison must traverse
that half. At 64 bits and one independent group the median ratio
was 1.41 (0.97–1.62). The evidence does not establish a blanket win.

Unlike R521 this measures only the executor given a rule. No
extrapolation of the learned question selector to wider graphs.
Per block draw 128 signed permutations per width and eight groups
per rule. Shared-prefix stress copies the first candidate's upper
priority bits into all others. Repeats and exact ties are allowed.
An independent filtering oracle keeps first ties. The archive audit
uses positional byte contributions and checks all 253952 indices.
See [R523](../r523/README.md) for a parallel competitor.

## Replay and format

    g++ -O3 -std=c++17 -mssse3 -Wall -Wextra -Werror scripts/r522.cpp -o /tmp/r522
    python -S scripts/r522.py /tmp/new522 /tmp/r522
    python -S scripts/audit_r523.py 522

Little-endian Xeon 8573C CPU 0, reported 2300 MHz unmanaged,
GCC 14.2, Python 3.12.14. Batch one rule. Fresh process per
block, fixed width order, shuffled jobs within width, parity
warmup and four timed passes. Shared process peak median 2780 KiB.
Each job records seed, width, method, stress flag, groups, total
ns for 512 rule executions and winner-index sum. Methods in order
are direct, early, table and (eight only) R520 vector tables.
Winner bytes are ordered by block, width, rule, stress then group.
Summary keys encode width, stress and uses. Arrays are min, ranks
9, 16, 23 and max, with nominal 98.93% median interval coverage
assuming independent continuous blocks. Ratio medians are paired.
Timing excludes fixture generation, loading and correctness checks.
