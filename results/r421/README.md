# R421 · Mixed reuse and persisted construction assets

[Protocol](../../research/R421.md) · [Host and creation times](meta.json)
· [Raw runs](runs.jsonl) · [Paired results](summary.json)

Run `bash scripts/replay_r421.sh /tmp/new-r421` from a full checkout.
Registration c279e31, collection ad811df. R419's horizon 80 and
trees 41911–3, paired with seeds 42101–3. Each stream contains
30000 requests. The distinct fraction counts different specifications
divided by total requests. Within seed, larger sets include smaller
ones. Draw repeats uniformly then shuffle. The three NPZ files
store zero-based R420 grid IDs by fraction. This workload includes
training inputs. It tests reuse economics, not new generalization.

## Setup-inclusive construction

Median of three paired block medians in ms. D recomputes native DP.
L fills an initially empty exact array on misses. E computes the full
exact array and writes a binary file. T pays R419 labeling, training,
packing, text conversion and binary write. Both E and T also pay
allocation, binary read and serving the requested 158-byte schedules.

|Distinct|Count|D|L|E|T|
|---|---:|---:|---:|---:|---:|
|5%|1500|436.30|28.00|483.94|97.06|
|25%|7500|426.19|113.48|485.02|98.45|
|50%|15000|428.94|220.07|486.94|98.22|
|90%|27000|420.70|399.83|485.97|98.31|

**Creation PASS** at 50%. T saved 55.37%, 50.43% and 56.45%
vs the fastest exact option within each block. Operating excess
was 0.1075%, 0.1103% and 0.1069%. At 25% T led in all three
blocks but by only 0.07% in one. Avoid treating that fraction
as a stable boundary. At 5% L won all three.

## Both binary assets already exist

Exclude initial creation only. D and L unchanged. Savings below
use paired medians within each block, relative to T.

|Distinct|E ms|T ms|E saving range|
|---|---:|---:|---:|
|5%|7.46|8.87|7.02% to 25.25%|
|25%|8.20|9.86|−5.47% to 21.22%|
|50%|8.84|9.77|−7.47% to 12.98%|
|90%|9.15|9.86|−1.66% to 11.27%|

**Persistence FAIL, joint H09 local FAIL.** At 50% E saved
9.55%, 12.98% and −7.47%, below 20% in every block. E remains
attractive when exact optimality matters and its 5640600-byte
array fits. T uses 321448–321816 bytes. Neither loading nor lookup
is free. The results do not show a reliable 20% advantage for
persisted exact lookup. Test a compact exact dictionary with
duplicate schedule sharing before recommending either for storage.

## Measurement limits and verification

GCC 14.2 -O3 -mavx2, double DP, one Xeon Platinum 8573C core 0,
uncontrolled 2300 MHz snapshot. Single requests timed in groups
of 1000, three shuffled passes. Raw fields are seed, repetition,
fraction index, arm, session setup ns and online ns. Reported
ranges cover three coupled model/workload pairs, without a
population interval. Binary files are temporary same-host data.
OS pages are warm. Writes include close without forced durable
sync. No cold storage, process launch, data preparation, peak
memory, energy or execution of emitted schedules is charged.
Reference arrays are outside timing. Total service value also
depends on how often each emitted schedule is executed.

All 4320000 responses matched corresponding builder outputs byte
for byte. Every restored E entry matched its source. Full exact
and predicted arrays matched R420's independently verified 35700
rows for every fit. Operating excess uses those long-double costs
weighted by observed request frequencies. No teacher speed claim.
