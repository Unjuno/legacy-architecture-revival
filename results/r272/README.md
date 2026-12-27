# R272 · Keep all probes and change execution

**Compiler PASS** under [42485b0](../../research/R272.md). All four
paths reproduced the R270 teacher banks and final tables on all 384
tasks, including every rotation. The original 256 words are unchanged.
[Raw](runs.jsonl) · [summary](summary.json) · [metadata](meta.json).

|Method|Mean compiler ms|Mean ms on 87 voting cases|
|---|---:|---:|
|R250 reference|1.297|5.669|
|NumPy execution, Python bitsets|1.264|5.526|
|R247 scalar native replay|0.548|2.352|
|R238 grouped execution and packed distances|0.411|1.784|

Grouped/reference time was 0.317 (97.5% paired interval 0.285–0.353),
or 3.16× faster. Seed ratios were 0.306, 0.313 and 0.329. Among the
87 voting cases the isolated NumPy scoring call averaged 242.4 µs
versus 112.9 µs including Python bit packing. The reference also
computes hard disagreement counts. Replacing only this call barely
changed overall compiler latency. Native execution, byte conversion,
grouping and symmetric pair scoring all contribute possible differences.
The other 297 banks skip probe generation altogether.

Each candidate produces 256 binary labels, held in four 64-bit words.
XOR and population count give the number of disagreements per pair.
For each candidate sum those counts weighted by each opponent's integer
likelihood. This is the same risk as summing per-word weight opposing
that candidate. Equal scores select the first candidate. The grouped
path accumulates in unsigned 128-bit integers. For these 16 candidates
and exponent cap 12, even 15 × 256 × 19^12 fits signed 64-bit range.

Run `bash scripts/replay_r272.sh /tmp/new-r272` with assertions enabled.
Runner 8598ed4. One pinned CPU, uncontrolled clock, GCC -O3 -mpopcnt,
CPython and NumPy. Four cyclic rotations per task. All 6,144 timing
slots audited, 87 complete risk vectors checked across implementations,
large-weight and four invalid-input tests passed. Summary reproduced
byte for byte. A fresh directory is required.

This is a previously inspected diagnostic. Timings include ranking,
packing, sampling when required and table selection. They exclude
acquisition, native library setup and serving. H1–3 NOT_RUN. No
independent memory or power comparison. Next run the grouped compiler
inside fresh acquisition with identical observations and measure the
whole build against R250 and first-minimum selection.
