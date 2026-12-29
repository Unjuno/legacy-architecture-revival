# R511 · Exact feature reachability

**Functional PASS, resource FAIL.** [Registration](../../research/R511.md)
c8749b6b · [runner](../../scripts/r510.py) b4b68e15 ·
[witnesses](witness.txt) · [host](meta.json) · [blocks](blocks.jsonl)
· [summary](report.json). The census traversal was factored into
[one header](../../scripts/closures_r511.hpp) in a48acc30 and a
byte comparison verified that the witness file was unchanged.

|Selector|Payload bytes|Median ns per question choice|Peak KiB|
|---|---:|---:|---:|
|MLP|2824|1642|1788|
|Reachable keys|13860|1255|1800|
|Frozen switch|0|394|1780|

The paired online/table ratio is 1.352 (rank interval 1.124–1.644).
The exact table retains 693 of 2692 keys from [R510](../r510/README.md)
and removes 39980 bytes. Neither the 2× speed nor the payload or
peak RAM gate is met. Differences between separately timed studies
are descriptive. The switch has no learned payload and different
quality. See [R509](../r509/README.md) for the accuracy comparison.

## Domain check

Any acyclic graph can be relabeled in topological order. The eight
input features are invariant to field renaming and swapping the
two endpoints. This covers the feature domain even though a final
tie between questions still uses the original field IDs. For each
of 2800472 naturally labeled strict partial orders, every cover
must appear among the observed arcs. All additional arcs can be
chosen from the remaining closure relations. Exactly 735918 orders
can be realized with 14 observed arcs. An incomparable pair always
remains available. A related pair can remain absent only if it is
a non-cover and at least 14 other relations exist. These conditions
also suffice by filling the remaining observation slots arbitrarily.
The witness header records both order counts and the key count.
Each line records a packed feature ID then eight predecessor masks.

The recursive down-set construction and [flat scan](../../scripts/check_domain_r511.cpp)
of all 268435456 forward edge subsets agree on both order counts
and every key. The flat scan uses implied predecessors for closure
testing and common intermediates for the cover test. Native scores
agree in rank across 16632 entries. Native choice parity covers all
512 graphs, eight sizes and three fits. The guarantee assumes R509's
input contract. Do not use the restricted table on a different
edge budget. See [R512](../r512/README.md) for further pruning.

## Replay

Same R510 format, fresh processes, four timed traversals after parity
checks per block, 21 shuffled blocks starting at 51101. Single pinned
Xeon 8573C core 0, 2300 MHz reported unmanaged, GCC 14.2 double
and integer, little-endian Linux. Batch one graph/size. Recursive
enumeration took 1.67 s, both checks together 11.82 s, conversion
7.44–7.73 ms per fit, excluding R509 training. Keep assertions on.

    for name in domain_r511 check_domain_r511 r510; do
        g++ -O3 -std=c++17 -Wall -Wextra -Werror scripts/$name.cpp -o /tmp/$name
    done
    export OPENBLAS_NUM_THREADS=1
    python scripts/r510.py /tmp/new511 /tmp/r510 /tmp/domain_r511 /tmp/check_domain_r511
    python scripts/audit_r510.py /tmp/new511
    cmp /tmp/new511/witness.txt results/r511/witness.txt
