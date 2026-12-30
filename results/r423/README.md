# R423 · Dense references preserve exact schedules

[Registration](../../research/R423.md) dc1ede3 · Collection f13d93d
· [Environment and conversion](meta.json) · [Raw timings](runs.jsonl)
· [Summary](summary.json) · [Repeat](repeat_summary.json)

Run `bash scripts/replay_r423.sh /tmp/fresh-r423` in a full checkout.
The worker reads R422 S and the archived R421 streams, seeds 42101–42103.
Each session reads an uncompressed file into a fresh vector and constructs
30000 schedules including validation. Seven shuffled passes per block,
one request at a time timed in groups of 1000. Rows give seed, pass,
fraction index (5,25,50,90%), arm, setup ns and online ns. Single Xeon
8573C core 0, uncontrolled 2300 MHz snapshot, GCC 14.2 -O3 -mavx2,
integer extraction, warm page cache. Writes include close without fsync.

**Local H09 PASS** for storage and bounded session overhead at 50%
distinct. P saves 16.83% and meets the 10% overhead ceiling in all
three blocks. Session medians in ms follow.

|Seed|S uint16|P dense|B aligned|P change vs S|
|---|---:|---:|---:|---:|
|42101|6.667|6.275|6.478|−5.88%|
|42102|6.753|7.112|6.219|+5.31%|
|42103|7.164|6.963|6.420|−2.81%|

The same-host repeat passed with changes from −2.63% to +4.14%.
These ranges describe paired blocks, without population inference.
At 5% distinct P cost 18.65% extra in block two. Avoid a universal
speed claim. B saved only 14.63% and was descriptive.

S occupies 1219676 bytes. P uses 1014411 and B uses 1041186.
The first little-endian uint32 gives row stride in bits (114 or 120),
followed by ten uint32 dictionary offsets and ten uint8 widths.
References run low bit first. B adds six zero bits per row.
Both retain S's 16-byte dictionary entries. Gzip is transport only.
[Independent decoding](../../scripts/check_r423.py) checks all 357000
indices per format, offsets, padding and dictionaries against S and
the R420 exact schedules. Native full-grid checks and 7560000 timed
outputs per collection matched. No generator in the lookup path.

From an existing in-memory S, conversion plus write adds 3.81–7.24 ms
for P and 3.88–6.00 ms for B. The summary adds this once to each
session in from_resident_S. P loses all three initial 50% sessions
on that basis. Building S itself still incurs [R422](../r422/README.md)
DP and selection costs. No cold disk, peak RAM, energy or downstream
service measurement. H1/H2/H3 remain open here. Next compare total
service cost including construction and execution against the learned
tree and lazy exact control before further format tuning.
