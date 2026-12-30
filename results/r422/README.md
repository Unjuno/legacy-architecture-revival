# R422 · Exact schedules share more pieces than complete rows

[Registration](../../research/R422.md) · [Host and creation](meta.json)
· [Timings](runs.jsonl) · [Primary summary](summary.json)
· [Timing repeat](repeat_summary.json) · [Repeat runs](repeat_runs.jsonl)

Run `bash scripts/replay_r422.sh /tmp/new-r422` from a full checkout.
Registration 0ea8765, collection 6f6a7e4. Replay all four R421
streams per paired fit and seed. Each stream constructs 30000
80-probe schedules. All exact variants return the same 158 bytes
as R420 for every one of 35700 inputs. T uses the R419 fitted
trees with approximate operating costs reported in R421.

## Storage

|Format|Row index bytes|Total bytes|
|---|---:|---:|
|E raw|0|5640600|
|W whole schedule|71400|4054430|
|8-byte chunks|1428000|1621820|
|S 16-byte chunks|714000|1219676|
|32-byte chunks|357000|1344288|
|T tree|—|321448–321816|

There are 25209 distinct whole schedules. Sharing by position
reduces duplication, but smaller chunks require more references.
The smallest exact dictionary S saves 78.38% of raw payload.
Its ten uint16 references per row account for 58.54% of its size.
T remains smaller. Size selection ignores timing. The archived
gzip wrappers are for distribution only. Each uncompressed file
has a little-endian uint32 width, one uint32 absolute byte offset
per chunk position, row-major uint16 references, then separate
fixed-width dictionaries with zero padding for the last chunk.
The [independent reader](../../scripts/check_r422.py) validates all
offsets, entries, indices, padding and decoded bytes.

## Session time in milliseconds

Warm binary reads into newly allocated vectors plus lookup or
prediction and common validation. Median of three block medians
over seven shuffled passes. Last column gives paired S savings vs T.

|Distinct|E|W|S|T|Saving range|
|---|---:|---:|---:|---:|---:|
|5%|6.672|7.408|5.322|8.695|34.00–41.45%|
|25%|7.638|8.478|6.358|9.118|30.26–33.44%|
|50%|8.260|8.534|6.981|9.316|2.33–32.84%|
|90%|8.414|8.775|6.878|9.535|27.08–30.60%|

**Local H09 joint UNCERTAIN.** At 50% distinct, S met the size
criterion and saved 32.84%, 25.06% and 2.33%. The registered
20% speed criterion requires all three blocks. A same-host repeat
saved 22.24%, 22.63% and 34.14%. This does not override the first
run. No population interval or independent workload claim.

Including initial creation at 50%, median totals were 500.24 ms
E, 523.92 W, 621.88 S and 101.90 T. S pays DP plus construction
and writing of all four candidates. W pays DP and its own build
and write. T pays historical labeling, training, packing, text
conversion and binary write. S is attractive for repeated exact
access if already available. T wins this creation comparison.
R421's lazy cache remains relevant for rare new inputs and was
not remeasured here. Next test reducing index size while keeping
random access and charging decode time.

## Verification and limits

Single Xeon Platinum 8573C core 0, uncontrolled 2300 MHz snapshot,
GCC 14.2 -O3 -mavx2, double DP, single requests timed in groups
of 1000. Each collection checked 10080000 outputs against reference
bytes. Raw rows store workload seed, pass, fraction index, arm,
setup ns and online ns. Three grid builds yielded identical
dictionary payloads. R420 references were checked before reporting.
Temporary files were page-cache warm. Writes include close without
durability sync. Auxiliary audit storage, peak RSS, energy, cold
disk, model execution and downstream service latency are excluded.
No H1/H2/H3 decision.
