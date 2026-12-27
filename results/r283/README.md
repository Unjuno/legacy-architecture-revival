# R283 · Majority shortcuts leave little work to remove

**H2 FAIL.** On the 768 R282 retry tasks with fresh evaluation words,
the compiled table lost 13 correct labels out of 49152 (0.0264 pp).
All blocks passed quality, transfer, payload and peak gates. None
established teacher gain over direct selection. All three excluded
a twofold speedup. H1/H3 NOT_RUN. R282's recurrence comparison remains
specific to its own baseline and executor.

|Route|Accuracy %|Mean µs / 64|Mean bytes|Median peak KiB range|
|---|---:|---:|---:|---:|
|Scalar vote g|99.634|3.268|18.88|642–644|
|Grouped vote j|99.634|3.372|18.88|644|
|Direct d|99.626|3.006|11|636–640|
|Compiled c|99.607|3.137|11|640|

The registered speedup uses the faster teacher mean in each block.
It was 0.985× (runs 1.019× and 0.935×). Student/teacher time ratios
and central 98.75% intervals were 0.842 [0.644,1.189], 1.095
[0.802,1.518] and 1.151 [0.872,1.546]. This does not establish a
slowdown. Only seven direct tables changed. Exact matches fell
from 728 to 727.

## Conditional limit on optimizing only voting cases

753 packed banks certified a majority. They use single238 on the
same 11-byte table as the student. The other 15 tasks showed 2.77×
speedup, but accuracy dropped from 94.479% to 93.125%. This small
subset is descriptive. Retain direct selection for this workload.

Let T be total fastest-per-block teacher time and C the student time
on majority tasks only, in seconds for the same calls. Remaining
student time is nonnegative, so speedup cannot exceed T/C if T and C
stay fixed. Even zero cost on all 15 remaining cases gives only
**1.006×** using measured student times. This is a workload-specific
limit on that intervention, not a bound on new executors.

As a post hoc sensitivity check, replace C with the teacher's own
time on majority tasks to cancel separate timing variation on the
shared path. Re-select the fastest teacher in each resample.

|Cohort|Shared / total|Actual speedup|Equal-cost ceiling [95%]|
|---|---:|---:|---:|
|R264|711/768|1.180×|1.276 [1.159,1.393]|
|R268 after probes|294/384|1.518×|1.830 [1.594,2.143]|
|R283|753/768|0.985×|1.070 [1.033,1.125]|

These are separate populations. R268 initially selected voting cases.
Intervals use 10000 paired task draws within blocks, seed 283, and
omit between-host uncertainty. For 2× under equal costs, voting must
consume at least half the teacher time. Next examine the quality and
vote-time share jointly across acquisition budgets before fitting any
new compiler. Keep majority shortcuts enabled for both sides.

## Reproduction

Run `bash scripts/replay_r283.sh /tmp/new-r283` with assertions enabled.
[Protocol 5906533](../../research/R283.md) · [host](meta.json) ·
[inputs](inputs.jsonl) · [gates](summary.json) · [cost](cost.json) ·
[sensitivity](share.json). Runner f1f5901.

Fresh keys 38401–3 × 1000 plus index. Each original trace and direct
table matched [R282 retry](../r282_retry/README.md). Stable loss sort,
cap 16, 19:1 weights per loss step, R250 compilation using 256 separate
probes. Direct construction averaged 7.532 ms, packing 0.052 ms,
compilation 0.104 ms and other conversion and checks 0.013 ms.
Initialization cost 687.644 ms once. Total 8.597 ms with setup /768.
No external calls or learned fitting. Excludes independent checks,
logging, source compilation and external answer acquisition.

One pinned CPU, uncontrolled clock, GCC -O3, integer voting, hot ASCII
input through 64 labels of length 70. Two processes, four rotated
groups of 16 calls per arm and task, six isolated VmHWM samples per
block and arm loading 256 models. Energy unmeasured. Gate intervals
use 10000 paired task draws seeded by block. All 5616 voting and 26
rejection cases passed. Integer labels, all final losses and serialized
student reconstructions checked. R264, R268 after and R283 summaries
reproduced byte for byte.
