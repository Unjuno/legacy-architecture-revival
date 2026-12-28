# R392 · Compact suffix storage preserves outputs, misses 2x

[Registration](../../research/R392.md) · [Workers](meta.json) · [Tasks](tasks.jsonl.gz)
· [Bounds](bounds.jsonl) · [Audit](audit.json) · [Summary](summary.json)

Run `bash scripts/replay_r392.sh /tmp/new-r392` from a full checkout.
Collection cf12e02. Fresh synthetic seeds 39201–3 ×128 after 90,125
graph exclusions. Direct overlap checks against R381, R385, R388,
R389 and R390. Earlier exclusions rely on generation. Full retrieval
can contain targets.

B always runs R383 search. S uses R391 certificates and dense suffix
storage. H changes only S's scratch layout. It stores a full unsigned
state/suffix key, node stamp and two integer weights per slot. Linear
probing checks the full key and stops at a match or stale stamp.
At most 48 observations insert keys per node in 128 slots. Descendants
may overwrite slots because the parent finishes scoring before descent.
The collision and reuse test exercises 256 stamps. Scratch size drops
from 2560 × 12 = 30720 bytes to 128 × 16 = 2048 bytes.

|Arm|Searches|Nodes|Build ms|Native s|Worker peak KiB|
|---|---:|---:|---:|---:|---:|
|B always|384|1737134|1044.7|2.189|16056–16220|
|S dense|27|187564|202.3|1.314|16064–16228|
|H compact|27|187564|205.7|1.318|16056–16220|

Equivalence PASS. Independent R177 enumeration checked every ordered
bank and global canonical optimum. All 3456 trials matched traces,
costs, tables and predictions. S and H matched node and leaf counts.
All recovered 350/384 languages and 48713/49152 long-word labels.
Peak PASS by observed maxima. The 8 KiB S/H difference is sensitive
to page granularity. All use a 13505068-byte construction index and
11-byte deployed table.

H saved 39.79% [36.68, 42.78]% native time versus B, FAIL at 50%.
The R391 descriptive 2.09x did not replicate (1.66x here). H spent
528 ms retrieving and 391 ms selecting questions. Even removing the
entire 206 ms build stage from the 1318 ms point estimate would
leave about 1112 ms against a 1094 ms target. This is a diagnostic
estimate because separate stage medians need not add. Next measure
whether reusing retrieval endpoint predictions can reduce acquisition
cost with unchanged question order. No teacher comparison.

Linux Xeon Platinum 8573C CPU 0, uncontrolled 2300 MHz snapshot,
GCC 14.2 -O3 AVX2 POPCNT, integer costs and double vote mass, one
thread, batch one. Three shuffled repeats, 27 workers. Sum task
medians plus median setup per seed. Includes simulated replies through
128 length-70 predictions. Excludes fixtures, calibration, transport,
compilation and audit. No external waits or power measurements.
