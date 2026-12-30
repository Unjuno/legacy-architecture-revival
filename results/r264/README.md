# R264 · A compact teacher already skips most votes

**H2 FAIL against the cap-16 teacher.** [Protocol 72a5d8a](../../research/R264.md).
The compiled student lost 27 correct answers on 49,152 fresh words
(0.055 pp). All blocks cleared accuracy, transfer, payload and median
peak gates. None established teacher gain over direct. All excluded
the required twofold speedup. H1 and H3 NOT_RUN.

|Route|Accuracy %|Mean µs / 64|Mean model bytes|Median peak KiB range|
|---|---:|---:|---:|---:|
|Teacher scalar g|99.6094|4.882|35.34|648–652|
|Teacher grouped j|99.6094|4.377|35.34|648–652|
|First table d|99.5239|3.342|11|640|
|Compiled c|99.5544|3.413|11|638–640|

The registered ratio uses the faster mean teacher in each block.
Speedup was 1.180× (runs 1.249× and 1.050×). Student/teacher time
ratios and paired 98.75% intervals were 1.038 [0.767,1.374],
0.849 [0.636,1.152], and 0.711 [0.515,1.308]. Direct and compiled
run identical code. Compilation changed 22 tables and gained 15
correct words over direct while recovering 716 versus 717 targets.

## Where savings remain possible

711 banks already reduced to a single table under R248 majority
packing. Both routes call single238 there. On the 57 remaining
tasks the compiled student took 2.816 µs versus 8.343 for grouped
voting (2.96×), scoring 95.614% versus 96.354%. These descriptive
means do not establish either threshold on that subgroup. Keep
majority packing. Next preregister a fresh voting-only stratum,
report screening costs and prevalence, and test both criteria without
generalizing to the overall mix. No architecture-wide limit follows
from a shared implementation.

## Reproduce

Run `bash scripts/replay_r264.sh /tmp/new-r264` with assertions enabled.
[Metadata](meta.json) · [inputs](inputs.jsonl) · [summary](summary.json).
Models are frozen from [R263](../r263/README.md), so only evaluation
words are fresh. R263 mean offline construction was 9.907 ms excluding
shared setup. No incremental teacher-only build cost was measured.
The R249 timing harness rotates four arms twice across processes,
four groups per arm per process, 16 calls per group. Raw binary-alphabet
ASCII through output bytes includes validation and transition composition.
One pinned CPU, uncontrolled clock, C -O3, integer operations, 64 words
of length 70 per batch. VmHWM is for a process loading 256 models and
streaming batches. Small differences are sensitive to page allocation.
No energy measurement or neural comparison.

Independent Python integer votes and reconstructed students matched
native results. 5,616 vote and 26 rejection tests passed. Reanalysis
reproduced R249, R250 and R264 summaries byte for byte.
