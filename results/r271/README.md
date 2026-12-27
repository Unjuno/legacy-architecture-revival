# R271 · Fewer internal probes save time, quality unresolved

**Compiler cost PASS, accuracy UNCERTAIN.** Keep 256 probes as the
reference. [Protocol a2da5e0](../../research/R271.md) · [timings and
outputs](runs.jsonl) · [summary](summary.json) · [host](meta.json).

|Probe budget|Uniform accuracy at length 70|Exact /384|Selection ms|Voting subset ms|Projected build ms|
|---|---:|---:|---:|---:|---:|
|0 (first minimum)|96.893%|243|0.003|0.006|25.737|
|16|96.970%|240|0.226|0.927|25.960|
|64|97.200%|243|0.476|2.020|26.210|
|256|97.343%|244|1.356|5.927|27.089|

The 64/256 time ratio was 0.351 (paired 97.5% interval 0.316–0.398).
Accuracy changed by −0.142 pp [−0.440,+0.063], crossing the −0.25 pp
limit. Seven tasks improved and 13 worsened. On 87 voting banks,
accuracy fell from 93.466% to 92.837%. The other 297 banks skip
sampling under both budgets. A 35.028 ms 64-probe extreme was retained.

Measured times cover selection including packing for positive budgets.
The final column adds archived R270 shared search, four probes,
validation and setup /384 after removing its packing and compilation.
The implied 3.25% reduction is a projection mixing runs. No measured
end-to-end or serving gain. H1/H2/H3 NOT_RUN. No new task evidence,
energy or peak memory comparison. Next test an exact implementation
of the 256-probe objective with packed disagreement counts, preserving
the sampled words and output bytes.

## Reproduction

Run `bash scripts/replay_r271.sh /tmp/new-r271` with assertions enabled.
Runner f359bbb, pinned CPU, uncontrolled clock, one task at a time,
Python and NumPy, integer weights and arbitrary-precision risk sums.
The four rotations consume the same initial segment of each task's
256-word stream. No new target labels. Both reference routes matched
R270. Scalar simulation and bit counts verified all 1,536 outputs
and the order of 6,144 timing slots. The 200,000-draw stratified
summary reproduced byte for byte.
