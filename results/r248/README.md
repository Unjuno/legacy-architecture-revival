# R248 | Wide teacher transfer clears the mean speed target only

**H2 UNCERTAIN** under [44dee73](../../research/R248.md). Both timing runs
exceeded 2× overall (2.543× and 2.625×), but only one block established
the required speed and only a different block established teacher gain
over direct selection. H1 and H3 NOT_RUN. This reuses the R242 synthetic
panel and an exact implementation of the truncated R245 likelihood teacher.

|Route|Accuracy %|Mean µs /64|Payload bytes|
|---|---:|---:|---:|
|Direct d|96.840|3.350|11|
|Teacher G, word stop|97.205|13.342|13–19466|
|Teacher J, eight-word stop|97.205|9.263|13–19466|
|Compiled c|97.198|3.588|11|

J was faster than G in all three blocks. Relative to J the student lost
3 of 49,152 correct predictions and ran 2.582× faster overall. The same
single-table code executes d and c. Their observed timing difference is
not evidence of an algorithmic difference. Direct recovered 593 languages
exactly versus 591 for c. The R244 narrow teacher reached 97.148% on
these tasks, only 0.057 pp below J. Using a wide teacher as the sole
cost reference would overstate the need for compilation.

|Seed|c / fastest teacher [98.75%]|Teacher minus direct pp [98.75%]|Median peak KiB c / J|
|---|---:|---:|---:|
|24201|0.263 [0.158,0.460]|0.287 [−0.183,0.751]|638 / 1532|
|24202|0.458 [0.316,0.671]|0.482 [0.153,0.916]|640 / 1320|
|24203|0.501 [0.332,0.774]|0.323 [−0.201,0.861]|638 / 1620|

All blocks met quality, transfer, peak and payload requirements. Peaks
cover 256 resident models per process. Intervals resample paired tasks
10,000 times per block, reselecting the faster teacher each draw.

## Cost mechanism and choice

638 majority cases store a two-byte tag and the leader only. The remaining
130 store count, total weight and up to 1024 weighted tables. A positive
margin greater than remaining weight certifies acceptance. Equality suffices
when the leader accepts, with symmetric rules for rejection. Triple-symbol
transitions are built only when reached and reused within a request. J takes
3.494 µs on majority tasks and 37.576 µs on disputed tasks. This variation
makes average speed sensitive to the sampled mix.

Mean shared acquisition was 4.275 ms per task from R242. Reranking and
packing took 1.020 ms and additional R247 compilation 32.033 ms on average.
The latter includes Python exact arithmetic. Median compilation was only
1.516 µs because majority cases bypass probe matching. Dividing 32033 µs
by 5.675 µs saved per batch gives about 5645 batches per task to recover
compilation against J under uniform reuse, stationary timings and tolerance
for the observed quality difference. Shared setup, auditing and energy
are excluded. No measured per-call saving against d. Prefer d where its
quality suffices. Next benchmark the narrow teacher in the same processes
and test transfer on fresh tasks before claiming a general speed gain.

## Replay

Run `bash scripts/replay_r248.sh /tmp/new-r248` from root. For analysis
alone link the numbered logs, peaks and repeat directory into a fresh
directory and run `python scripts/r237_analysis.py DIR --r244 results/r248/inputs`.
Legacy build_ms fields ending in _ns contain means in milliseconds.
components.json records min/median/max in nanoseconds, versions and CPU.
Single thread, uncontrolled clock, GCC -O3, signed int64 votes, trusted
offline little-endian payloads, raw ASCII through 64 length-70 labels.
Two processes, six rotations of 16 calls per task, three fresh peak
processes per arm per block per run. All outputs matched archived labels.
5,616 voting cases and 26 rejection checks passed. The first run reached
the reporting step before its script was present. That step was rerun on
the saved inputs and the audit reproduced byte for byte.
