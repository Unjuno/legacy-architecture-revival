# R842 | Read evidence only when the answer depends on it

[Protocol](../../research/R842.md) · [Raw](runs.jsonl.gz) · [Analysis](summary.json) · [Setup](meta.json)

**PASS** on one triple under the R841 density mixture. Mean time with
in-memory indexed SQLite fell from 1,836 to 567 ns per session,
69.14% saved (paired pass interval 66.10–71.53%). The same evidence
was available in both arms. The gate consulted it in only 9.89% of
sessions. All responses matched the full-information R595 program.

|Queries per session|Reads with gate|SQLite always / gate ns|Dictionary always / gate ns|
|---|---:|---:|---:|
|1|0.0989|1836 / 567|489 / 436|
|5|0.3723|3844 / 2843|2064 / 2400|
|35|0.6193|12702 / 10433|10091 / 10042|

Mixture-weighted means. Always reads once per session. All three
dictionary intervals include zero savings. For five queries the point
estimate favors eager dictionary lookup. If each read added the same
fixed delay, the gate would break even at about 536 additional ns per
read (336 ns overhead divided by 0.628 avoided reads, using unrounded
values). This projection assumes unchanged scheduling and cache behavior.
Under fair bits, SQL saved 67.43% for one query but only 4.48% for 35
(interval −3.84 to 11.42%). Secondary comparisons are descriptive.

## Why the gate uses the minimum observations

Edge 01 is the only unknown. A diagonal for either endpoint depends on
that edge exactly when one other neighbor is present. Other diagonals
and visible cross edges are fixed. In the OR over the three pairs,
any known positive settles the hit. Otherwise a dependent term makes
the whole answer equal to the hidden bit. If none exists the answer is
false. Both worlds have positive probability. An exact algorithm must
distinguish them when any requested answer differs. One read then
suffices for the whole session. This proof assumes no side information
or reuse between sessions. It guarantees a read count, not a time saving.

R841 summary replay matched. The independent checker compares both
worlds for each of 35,840 single requests, instruments the gate and
verifies every archived answer mask and read count against independent
OR evaluation and the R595 compiler. The five-query panel samples one
subset per world and pass. The single-query panel times 35 separate
sessions together per world. Thus clock and loop overhead differ between
panels. Confidence intervals describe ten shuffled passes on one host.

## Scope and replay

Both arms specialize the already fitted degree-two rule for Boolean
hits. No generation calls or proposal serialization. This is local
retrieval of pre-existing synthetic facts, excluding labeling, graph
construction and upstream fitting. Once per run dictionary setup cost
66,939 ns and SQLite population from it cost 1,610,642 ns including
connection and schema. Neither is charged per query. Timing includes
Python dispatch and a shared read counter. Hot in-process data, fixed
grammar, no real text, teacher comparison or peak RAM measurement.
Next test multiple unknowns where one observation can settle several
requested hits and query order becomes a decision.

Runner 478badcf, AMD EPYC 9V74, clock uncontrolled, Linux CPython
3.12.14, SQLite 3.53.1, one pinned CPU, integer/Boolean operations,
cyclic GC off. World index i encodes ten lexicographic bits most
significant first. Each arm stores elapsed ns, reads, hit bitmask.
Summary pass ranges are min/median/max for dictionary eager/gated,
SQL eager/gated and gate reads. Savings triples are estimate and 95%
limits. Analysis uses NumPy 2.3.5 and R841 dependencies.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
taskset -c 2 python scripts/r842.py "$D"
python scripts/check_r842.py "$D"
~~~

For audit alone copy runs.jsonl.gz into an empty directory and run the
checker with assertions enabled. Compressed replay matched summary.json.
