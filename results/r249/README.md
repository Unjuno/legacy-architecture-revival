# R249 | A cheaper teacher changes the transfer decision

**Robust advantage failed.** H2 is UNCERTAIN against the wide teacher
and FAIL against the narrow control under [2892bab](../../research/R249.md).
Fresh synthetic topologies, 768 tasks, 49,152 held-out words. H1/H3 NOT_RUN.

|Route|Accuracy %|µs per 64|Mean payload bytes|Median peak KiB range|
|---|---:|---:|---:|---:|
|Wide teacher J|97.736|7.191|2520.61|1240–1324|
|Narrow teacher j|97.666|3.795|36.52|648–652|
|Compiled c|97.658|3.055|11|640|
|Direct d|97.329|3.438|11|638–640|

The wide teacher gained 34 words over narrow. The student lost 38 versus
wide and four versus narrow. Against direct it gained 162 words (33 tasks
better, 13 worse) but recovered 605 languages exactly versus 608. Direct
and compiled use identical code, so their timing difference gives no
architectural advantage. All models are classical and attention-free.

|Seed|c / wide [98.75%]|c / narrow [98.75%]|
|---|---:|---:|
|24901|0.392 [0.263,0.593]|0.800 [0.641,1.001]|
|24902|0.408 [0.276,0.625]|0.895 [0.713,1.131]|
|24903|0.488 [0.342,0.722]|0.728 [0.600,0.916]|

Both teachers met quality, transfer, payload and peak comparisons in all
blocks. Only 24903 established teacher gain over direct. All wide intervals
cross 0.5. All narrow intervals exclude it on the unfavorable side.
Wide speedup was 2.354× (runs 2.317× and 2.400×), narrow 1.242×
(1.255× and 1.226×). This replicates R248's mean wide speedup above 2×
but fails to establish it at the required confidence. The narrow teacher
collapses to one table in 708 cases versus 669 for wide. The grouped
early exit path won in every block at both widths.

## Costs and use

189 tasks used four extra answers after 44. Mean common acquisition was
4.123 ms, wide reranking and packing 1.100 ms, extra compilation 26.906 ms.
At 4.136 µs saved per batch versus wide, the last component takes about
6,506 batches to recover with equal reuse and stable costs. This estimate
excludes setup, evaluation and auditing. Offline processes overlapped
during part of collection. Narrow packing alone took 0.017 ms using
already ranked candidates, so a standalone narrow break-even is unknown.
Summary build_ms fields are means in milliseconds despite legacy key suffixes.

Prefer direct selection for exact recovery or low reuse if its word quality
suffices. For higher word accuracy use narrow voting as the cost baseline.
Next compare compiling that narrow vote directly against wide compilation
including standalone preparation. The current wide route pays for many
extra candidates without a clear accuracy advantage after transfer.

## Reproduce and audit

Run `bash scripts/replay_r249.sh /tmp/new-r249` from root. tasks/meta.json
describes the acquisition host. Xeon Platinum 8573C, uncontrolled clocks,
GCC 14.2 -O3, Python 3.12.14 and NumPy 2.3.5. Single thread per process.
Byte tables and signed 64-bit votes. Two separate deployment processes,
six rotations of 16 raw ASCII to label calls per route per task, three
fresh peak processes per block and route per run (256 models). Bootstrap
paired tasks within each seed 10,000 times, reselecting the faster exact
teacher per width. summary.json reproduced byte for byte. Gate order is
quality, gain, transfer, latency, memory, payload. Diagnostics are secondary.

The independent acquisition checker passed all 768 traces, including
counterfactual extensions excluded by the policy. Wide compilation checked
scalar pairwise costs on disputed cases. Both native teacher paths matched
full votes and both single tables matched saved labels. 5,616 stopping
cases and 26 rejection checks passed. Inputs and raw samples are stored
alongside the audit. No evidence here about natural-language teachers.
