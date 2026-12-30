# R265 · Conditional speed replicated, quality unresolved

**H2 UNCERTAIN.** Fresh voting banks gave a 2.651× mean speedup
(runs 2.698× and 2.602×) with 0.496 pp lower accuracy. Teacher
accuracy missed 95% on average. No block established that quality
floor. The last block excluded it. The registered rule requires
the same failed gate in every block to declare FAIL. This result
does not overturn R264's failure on the full distribution.

|Route|Accuracy on 49,152 words|Mean µs/64|Payload bytes|Median peak KiB|
|---|---:|---:|---:|---:|
|Grouped teacher|94.055%|11.200|314|720|
|Scalar teacher|94.055%|22.804|314|720|
|Compiled table|93.559%|4.226|11|640|
|Direct first table|92.489%|3.329|11|640|

|Seed|Student minus teacher pp [98.75%]|Student/teacher time [98.75%]|
|---|---:|---:|
|26501|−0.665 [−1.172,−0.189]|0.368 [0.276,0.488]|
|26502|−0.092 [−0.592,0.439]|0.442 [0.256,0.827]|
|26503|−0.732 [−1.294,−0.165]|0.331 [0.245,0.442]|

Only the middle block established transfer within 1 pp. It was the
only block that did not establish 2× speed. Teacher gain over direct
was unresolved on seed 26501. Payload and peak passed throughout.
All timings retained. Across 16-call group averages, compiled median
was 1.764 µs per batch and maximum 2561.022 µs. Direct median was
1.764 µs and maximum 318.060 µs. The shared kernel and large extremes
preclude interpreting their mean gap as an architectural speed effect.

## Costs and failure analysis

768 of 10,005 builds qualified (7.68%). Build time totaled 101.034 s,
including 78.784 s for excluded tasks. Setup took 0.604 s. This
amounts to 132.34 ms per selected task including rejected work,
versus 28.97 ms for an accepted build alone. Screening elapsed time
was 104.299 s before held-out evaluation.

Compilation changed 411 direct tables. It improved mean accuracy
over direct but recovered only 125 targets exactly versus 162.
The teacher got 627 words right that compilation lost, with 383
changes in the opposite direction. The true table was present in
584 banks. Uniform length-70 agreement was 92.405% for direct,
93.458% compiled and 98.925% with hindsight selection. This leaves
room to investigate selection even without expanding the bank.
Next test additional discriminating observations on a frozen
ambiguous bank against equal-budget random probes, charging both
acquisition and compilation. Do not deploy the oracle.

All 5,616 vote tests and 26 rejection tests passed. Screening replay
verified target sequences, selection order and accepted labels.
R249, R250, R264 and R265 gate summaries reproduced byte for byte.

## Scope and reproducibility

[Protocol 7d0ac1e](../../research/R265.md) · [all attempts](screen.jsonl) ·
[selected builds](selected.jsonl) · [screening cost](screen_summary.json) ·
[serving results](summary.json) · [metadata](meta.json).

Run `bash scripts/replay_r265.sh /tmp/new-r265` from the repository
root with assertions enabled. Screening launched at 9ad5fc6. The
published script includes the subsequent analysis. Topology seeds
26501–03 use disjoint canonical transition sets including exclusions
through R263. The key is seed × 10000 plus attempt index. Peak file
prefixes use the first selected key in a block divided by 1000 with
integer truncation, following R249. Each accepted bank has at least
two records. No eligibility check uses held-out scores. This estimates
conditional performance under synthetic 5% observation noise.

The selection log records all six R260 timing stages, observed question
counts, targets and bank sizes. Timing charges include rejected builds.
Elapsed screening includes target generation and logging. Compilation
of the native binaries, validation of the research artifacts and the
subsequent serving benchmark are separate. Screening out collapsed
banks is an experimental sampling cost. A deployment can serve those
banks directly. No incremental compilation break-even inferred.

One pinned CPU, uncontrolled clock. R263 construction uses GCC -O3
AVX2 POPCNT. Serving uses C -O3, integer transitions and 64-bit vote
weights. Two processes, four rotating groups per arm per task, 16 calls
per group. Each call validates and processes 64 raw ASCII words of length
70 and writes 64 labels. Peak is Linux VmHWM for a separate process
loading 256 models, six readings per arm per seed. No energy measurement.
No external model calls. All comparisons are classical. H1/H3 NOT_RUN.

The [diagnostic](diagnostics.json) uses target access only after
selection. It counts agreement over all length-70 binary words by
product automaton for each available table. The oracle is the best
individual table in that bank given the target. It is neither a
deployable selector nor an upper bound on voting. Teacher comparisons
use held-out samples. Do not subtract metrics across these populations.
