# R250 | Narrow compilation pays off with reuse, misses 2× inference

[Registered comparison 8b3aa90](../../research/R250.md). **Local H09
UNCERTAIN, narrow H2 FAIL.** Replaying R249 with standalone construction
reduced mean build time by 80.3%. All blocks established the cost target,
but two could not exclude more than 0.1 pp accuracy loss. The wide H2
replay remains UNCERTAIN. H1 and H3 NOT_RUN.

|11-byte artifact|Build ms|Compilation alone ms|Correct /49152|Exact /768|µs /64|Own teacher speedup|
|---|---:|---:|---:|---:|---:|---:|
|16 candidates w|6.757|0.540|47991|612|3.323|1.155×|
|1024 candidates c|34.344|28.028|48001|605|3.379|2.239×|

The narrow student scored 97.638% versus 97.666% for its teacher. Direct
selection scored 97.329%, recovered 608 languages and took 3.379 µs.
All single tables share code. The narrow student used 636–640 KiB median
peak per 256 models versus 648–652 KiB for its teacher. The teacher
comparison selects the faster execution per block, including in resamples.
The narrow teacher averaged 3.838 µs with that selection.

|Block|Narrow/wide build [97.5%]|Narrow minus wide pp [97.5%]|w / teacher latency [98.75%]|
|---|---:|---:|---:|
|24901|0.203 [0.156,0.277]|−0.159 [−0.494,0.085]|0.769 [0.609,1.021]|
|24902|0.186 [0.147,0.249]|+0.055 [−0.250,0.354]|0.893 [0.721,1.117]|
|24903|0.202 [0.156,0.276]|+0.043 [−0.067,0.171]|0.957 [0.767,1.181]|

## Reuse and recommendation

For uniform reuse, mean extra compilation time divided by observed mean
saving per batch gives about 1,050 batches for narrow and 6,696 for wide.
Both satisfy the point quality screen. These are estimates under fixed
timings. Each revision incurs a new build. At 100 batches narrow compilation
costs an extra 0.489 ms per task. At 10,000 it saves 4.610 ms (exploratory
95% interval 0.641–8.052 ms). sensitivity.json resamples tasks within
blocks 10,000 times with seed 25001, keeping build and latency paired.
67 draws had no positive per-call saving. Interval estimates exclude
between-host variability. See costs.json for totals through one million.

Prefer narrow voting for low reuse when direct quality is insufficient.
For repeated use consider compiling only disputed tasks. In 708 cases
the narrow teacher already stored exactly the same table plus a two-byte
header. A global crossover does not establish savings on those cases.
Next compare selective compilation on the other 60 against exact voting,
including error concentration and per-task reuse. This is a conditional
deployment question, separate from the failed population speed test.

## Reproduce

Run `bash scripts/replay_r250.sh /tmp/new-r250`. Same synthetic seeds and
observations as R249. Native acquisition repeated once per task, mean
6.057 ms charged to both widths. Each then sorts final losses and builds
its own bank and student. Setup, validation and logging excluded. Shared
setup in meta.json. Relative cost depends on the Python compiler. Median
build was 5.596 versus 5.844 ms, much closer than means because most
tasks bypass probes. summary.json build_ms fields use ms despite suffixes.

Xeon Platinum 8573C, uncontrolled clock, single thread, GCC 14.2 -O3,
byte transitions and integer voting. Seven rotations of 16 calls from
ASCII to 64 decisions, twice in separate processes. Three peak processes
per route per block per run. Paired task bootstrap with 10,000 draws.
All 768 narrow artifacts independently reconstructed from serialized votes.
Wide tables reproduced R249. All native labels matched, 5,616 vote fixtures
and 26 rejection checks passed. Reanalysis reproduced R249 and R250
summaries and R250 costs byte for byte.
