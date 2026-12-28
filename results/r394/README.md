# R394 · Fixed panel addressing

[Registration](../../research/R394.md) · [Workers](meta.json) · [Raw](tasks.jsonl.gz)
· [Paired audit](summary.json)

Run `bash scripts/replay_r394.sh /tmp/new-r394` from a full checkout.
Collection 0cd442a. R392 synthetic replay, seeds 39201–3. All use
R393 H vote expansion and R392 compact search. B retains general
endpoint lookup. S checks the first 24 query IDs map to logical
columns 111 through 134, then reads their packed positions directly.
H also groups the 24 indices by answer. For each matching endpoint,
the SIMD equality byte represents −1. Subtract it for a zero reply
and add it for a one reply. This preserves zeros minus ones per
state without masking by sign. Only the first 24 additions change
order. The retrieval cut is evaluated after the entire panel.

|Arm|Retrieval ms|Native s|Worker peak KiB|
|---|---:|---:|---:|
|B generic|536.6|1.195|16072–16228|
|S direct|451.0|1.080|16052–16232|
|H grouped|472.0|1.122|16056–16232|

H saved 12.04% [7.65, 16.50]% of retrieval and 6.16% [2.56, 9.50]%
of total time. Both central 97.5% intervals cross their registered
thresholds, hence UNCERTAIN. S had the lowest observed time. Its
comparison is exploratory. Extra indirect reads and different loop
scheduling could explain H's smaller gain. No causal attribution.
Retest S on fresh graphs against both generic retrieval and always
search before claiming a cumulative speedup.

Equivalence PASS. All 3456 trials reproduced the ordered banks,
questions, costs, tables, predictions, visits and leaves checked
against R392. Same 350/384 exact and 48713/49152 word results.
A separate native test compares ordered banks for every positive
answer count from 0 through 24 on an alternate panel. Specialized
access requires this fixed layout. No new accuracy or teacher test.

Linux Xeon Platinum 8573C CPU 0, uncontrolled 2300 MHz snapshot,
GCC 14.2 -O3 AVX2 POPCNT, integer costs and double vote mass, one
thread, batch one. Three shuffled repeats, 27 workers. Sum task
medians plus median setup per seed. Includes simulated replies
through 128 length-70 predictions. Excludes fixtures, calibration,
transport, compilation and audit. No external waits or power data.
