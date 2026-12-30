# R689 | Pay for only the first decisions

[Protocol](../../research/R689.md) · [per-seed results](report.json) · [width sweep](../r685/README.md)

At width 20, store one question ID per binary heap position for the first L levels. Keep the R682 two candidate bitsets up to date during traversal. Resume online splitting when the prefix ends. This computes the same policy. The full graph is unnecessary to build a prefix.

|Levels|Logical bytes (first seed)|Max RSS KiB|Setup s|Warm µs|µs per task at 100 uses|At 10000|
|---|---:|---:|---:|---:|---:|---:|
|0|310593|10240|0.222|1973|4196|1995|
|10|311616|10240|0.390|392|4302|434|
|14|326976|10368|1.368|84|13768|226|
|16|376128|10496|2.238|62|22442|287|
|Full graph|1870415|11648|11.059|5.94|110596|1112|

PASS for the registered warm 16-level comparison against online, 31.81×, 31.40× and 32.32× under 384 KiB of logical model storage. The cap counts fixed-width rule IDs, question masks, hit bitsets and heap bytes including slot zero. Python objects and working space raise actual memory. Peak RSS increased against online. All 768 paired tasks had identical traces and masks across five methods. The audit also checks every reachable prefix position against the R686 graph digest. Full graphs were regenerated from the R685 raw intermediate trees with the R686 encoder and retained here for replay.

Setup includes table construction, prefix compilation and loading. Full graph setup combines archived R685 build, R686 graph conversion and current load. In R686 the question header was prepared with preorder, so this excludes a small shared preparation cost. Disk writes, audit and common task creation excluded. Projections add setup divided by reuse count to each seed median, then take the median across seeds. They are not long-running throughput tests. Among tested choices prefer online at 100 uses and depth 14 at 10000 on this host. The primary warm speed result alone would select a more expensive configuration at both reuse counts.

Synthetic active acquisition only. No teacher-speed claim. CPython 3.12.14 standard library, Intel Xeon Platinum 8573C, uncontrolled clock, single CPU 2, integer operations, batch one, one warmup. Randomized samples with deterministic error positions. Follow up by testing the 14-level choice on independently sampled masks and varied fault timing, including cost of real queries if available.

Run from repository root. A fresh directory prevents overwriting measurements.

```bash
python -S scripts/check_r689.py results/r689
D=$(mktemp -d)
bash scripts/run_r689.sh "$D/run" results/r689
python -S scripts/check_r689.py "$D/run"
```
