# R517 · Full acquisition and downstream replay

**Resource FAIL.** [Plan](../../research/R517.md) 69d22132 ·
[native](../../scripts/r517.cpp) and [driver](../../scripts/r517.py)
e2de8a2f · [blocks](blocks.jsonl) · [summary](report.json) · [host](meta.json)

|Selector|Parameter bytes|One group ns|Eight groups ns|One group peak KiB|
|---|---:|---:|---:|---:|
|Binary64|2824|2323|4375|3084|
|Binary32|1412|1941|3884|3084|
|R515 levels|2595–2730|1473|3455|3088|
|R509 switch|0|1091|3215|3072|

Each time covers one acquisition and all indicated groups. Levels
versus binary32 achieved paired speed ratios of 1.322 (1.245–1.381)
for one and 1.147 (1.033–1.231) for eight. Even versus binary64
the one-group ratio is 1.560 (1.357–1.779). The 4 KiB peak excess
is at page scale. Process peaks include common input buffers holding
eight groups for both workloads. Selector bytes include the levels
coefficient aid, exclude common code and the shared eight-byte
output rule. No offline training or compilation in these times.
See R509 and R513 for upstream costs.

On each clean synthetic task the driver provides unordered pair
identities and a synthetic answer source. Eight direction and 14
precedence observations feed a single additional question. The
selector has no access to the hidden order. The builder applies
closure and balance sorting to produce eight bytes, then selects
the lexicographic winner in each candidate group. Batch one, 512
archived graphs × eight sizes, fresh groups seeded 51700. Task
materialization, model loading, validation and I/O are excluded.
Real response latency is unknown. No language or teacher claim.

Python tuple rankings and archived R509 rule bytes check native
warmup outputs and timed winner sums. For the three learned fits
the eight-group correct counts were 28306, 28377 and 28272 out of
32768, identical across all three implementations. Switch achieved
27862 with different choices. These are sampled outcomes on reused
graphs. Prefer R509 exact probabilities for quality. Each binary
output record has eight rule bytes, the question index and eight
winner IDs. Gold holds only winner IDs. Order is graph then size
as R509. Single-group trials use the first winner.

Fresh processes on Xeon 8573C CPU 0, reported 2300 MHz unmanaged,
GCC 14.2, Python 3.12.14. Each shuffled block rotates fits and
uses four passes per process after full parity warmup. Raw values
are ns, peak KiB and winner sum. Ratio arrays show min, ranks 6,
11, 16 and max over 21 paired blocks. Intervals reflect block
variation only. Requires little-endian x86 with POPCNT and assertions.

    g++ -O3 -ffp-contract=off -mpopcnt -std=c++17 -Wall -Wextra -Werror scripts/r517.cpp -o /tmp/r517-64
    g++ -O3 -ffp-contract=off -mpopcnt -std=c++17 -Wall -Wextra -Werror -DR516 scripts/r517.cpp -o /tmp/r517-32
    python -S scripts/r517.py /tmp/new517 /tmp/r517-64 /tmp/r517-32
