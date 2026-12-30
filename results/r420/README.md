# R420 · Construction payback depends on reuse

[Protocol](../../research/R420.md) · [Host](meta.json) · [Timings](runs.jsonl.gz)
· [Primary results](summary.json) · [Post hoc boundaries](boundary.json)

Run `bash scripts/replay_r420.sh /tmp/new-r420` from a complete checkout.
Registration cbd7ea5, collection 6e8073f. Use R419's 80-probe
schedule family and frozen trees. For each paired fit and workload
(41911–3, 42001–3), cycle a random permutation of all 35700 inputs
or its first 256 entries. Every method emits 158 validated bytes.
D recomputes the DP. T traverses a resident multi-output tree.
E builds every exact policy at startup. L fills the same direct
address array only on misses. All start with empty application
caches. No eviction. The first 30000 broad requests are distinct.

## Setup-inclusive construction time

Milliseconds, median of three paired block medians. Each block
uses three shuffled repetitions. Raw ranges by block in the summary.

|Workload|Requests|D|T|E|L|
|---|---:|---:|---:|---:|---:|
|Broad|1000|13.19|90.99|485.10|15.62|
|Broad|10000|159.17|97.15|488.64|142.49|
|Broad|30000|497.42|107.77|495.75|441.15|
|Broad|100000|1523.44|127.14|512.35|539.97|
|Recurring|1000|12.64|87.92|493.25|5.77|
|Recurring|10000|154.86|90.10|495.74|12.00|
|Recurring|30000|434.92|94.46|502.44|16.61|
|Recurring|100000|1469.02|110.97|528.88|35.61|

**H09 local PASS** at 30000 distinct requests. Relative to the
fastest exact alternative within each block, T saved 78.04%,
74.42% and 74.69%. Mean relative expected operating excess was
0.106%, 0.107% and 0.109%. On all 33652 specs outside training
the corresponding means were 0.111%, 0.112% and 0.112%. These
are finite grid values. No population confidence interval from
three coupled workloads. L won every recurring comparison.

Post hoc, the last broad prefixes at which T failed to beat all
exact methods were 6000, 7000 and 6000 requests on a 1000-request
grid through 100000. This does not locate a universal crossover.
At 30000 requests the construction advantage was 314–340 ms.
Operating each emitted policy once adds 890–924 expected probe
equivalents in aggregate. If each such unit takes the same serial
time, divide the construction advantage by those extra units.
Break-even is 344–382 µs per unit. More executions per policy
reduce that threshold proportionally. No service cost was measured.
Do not interpret construction savings as total deployment savings.

## Scope and checks

Single Xeon Platinum 8573C core 0, uncontrolled 2300 MHz snapshot,
GCC 14.2 -O3 -mavx2, double DP. Scalar requests timed in chunks
of 1000. T includes historical R419 labeling, training and packing
(78–94 ms per fit) plus local text loading. E and L include allocation
and initialization of 5640600 payload bytes each. T uses 321448–
321816 resident node bytes. E includes population. Reference arrays
are separate audit overhead. Their preparation warms hardware
and files. No claim about cold disk, peak RAM, energy, compiler
time, shared input production or actual communication. Cached hits
still copy and validate outputs. L misses additionally validate on
insertion. Preexisting populated databases and cross-run persistence
would change the comparison.

Every timed output was checked against the reference after each
chunk (7.2 million calls). Independent Python traversal checked
all tree outputs. Long-double DP using closed-form probabilities
verified every exact state to 1e−10 absolute tolerance and evaluated
all tree costs. Each fit's .bin.gz stores lexicographic unequal
(s,l,price) rows, 158 exact bytes then 158 predicted bytes.
Values archives use the same order. Timing records are workload
seed, fit, repeat, arm (lowercase recurring), cumulative requests,
setup, eager population and cumulative online nanoseconds. R419
offline charges are added in analysis. Next test mixed reuse and
persisted exact lookup before adopting the tree outside this setting.
