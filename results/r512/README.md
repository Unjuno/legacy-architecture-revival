# R512 · Keep only possible winners

**FAIL for the sparse payload budget.** [Protocol](../../research/R512.md)
bb99819c · [census](../../scripts/r512.cpp) and [export](../../scripts/r512.py)
a48acc30 · [live flags](live.txt) · [record](report.json)

|Fit|Records over eight sizes|Bytes|
|---|---:|---:|
|50901|1879|7532|
|50902|1807|7244|
|50903|1842|7384|

Every export fits the four-byte record format. None fits the
2824-byte MLP budget. The previous shared-key table used 13860
bytes. This experiment changes both pruning and layout. Independent
dictionaries repeat keys across sizes. The result does not rule out
a more compact representation.

## Why omission preserves decisions

For each R511 closure, incomparable candidate pairs cannot be
removed. Non-cover relations can be hidden by observing them,
subject to the remaining budget after covers. When there are exactly
14 relations, all are observed and only incomparable pairs compete.
Otherwise, a candidate can be maximal iff every strictly better
competitor can be hidden at once. There are enough remaining
relations to fill any unused slots while excluding this candidate.
Ties are kept. The census compares explicit counts of better
competitors to a second test based on the highest mandatory score
and the first optional score beyond the removal budget. Both tests
agreed throughout all 735918 realizable closures for 24 fit-size
combinations. This is a structural guarantee conditional on R511's
rank mapping and domain. No hidden task order is used.

The live file contains the two order counts then each R511 key
and 24 flags in fit order. Sizes are 2, 6, 16, 64, 4, 12, 32,
128. Binary files start with eight little-endian uint16 cumulative
record ends. Per-size records in key order use the high 23 bits
for feature values (4,1,3,3,3,3,3,3 bits) and the low nine bits
for the dense rank. Absent keys score −1. First maximum retains
the original tie policy. Decoding matched all 12288 R509 decisions.
Enumeration and cross-check took 7.22 s once and export took
5.27–8.67 ms per fit, excluding R511 and replay. No runtime or
peak RAM comparison. Next quantify how much sharing across sizes
is needed before benchmarking a new layout.

    g++ -O3 -std=c++17 -Wall -Wextra -Werror scripts/r512.cpp -o /tmp/r512
    OPENBLAS_NUM_THREADS=1 python scripts/r512.py /tmp/new512 /tmp/r512
    cmp /tmp/new512/live.txt results/r512/live.txt
    for fit in 50901 50902 50903; do cmp /tmp/new512/$fit.bin results/r512/$fit.bin; done
