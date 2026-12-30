# R169 · Fused column update — UNCERTAIN

[Protocol](../../research/R169.md), frozen e61981f's R168 design extended at 52c3d42. Fresh synthetic development, 768 distinct targets, 28 calls with independent 5% flips. B byte arrays, P NumPy unpack, F packed rows as P and fused C column updates. Exact recovery 674/768 across all routes. Dense replay, isolated B/F replays and 68 differential cases passed. The initial shortlist, transcripts, chosen IDs and outputs matched. Differential cases include every packed byte, both answers, partial bytes, guard values and the full catalogue length.

|Seed|Exact|Mean total µs B / P / F|F/B [paired 95%]|F/P [paired 95%]|Peak KiB B / F|
|---|---|---|---|---|---|
|16901|225|3129 / 3366 / 2901|0.927 [0.829,1.038]|0.862 [0.770,0.965]|186508 / 137600|
|16902|230|2490 / 2905 / 2683|1.077 [0.965,1.208]|0.923 [0.817,1.043]|186496 / 137592|
|16903|219|2847 / 2972 / 2827|0.993 [0.890,1.103]|0.951 [0.850,1.063]|186512 / 137600|

The second F/B upper bound exceeds 1.15. Only the first F/P interval excludes parity. F remains a memory option. No robust latency win. All routes deploy the same interpreter. Next repeat timing on fresh tasks with randomized within-task repetitions and task-level aggregation to separate scheduling variation from layout overhead.

## Storage and cost

Each packed byte indexes eight one-byte increments after XOR with a broadcast answer. Costs never exceed 28, so adding a 64-bit word cannot carry between lanes. The last six catalogue entries use scalar updates. This removes the per-question full column temporary. Storage is 7162918 bytes plus a 2048-byte lookup vs 57246308 bytes for B, with 224056 bytes of common panel codes. Linux peak RSS fell about 26% in separate processes. The shared library initializes the lookup once even in B, conservatively charging its storage only to F in the array comparison.

Offline preparation peak 248192 KiB, dense preparation 2.199 s, extra packing 0.033 s, archived common R152 question selection 0.301 s. [Exploratory cost](cost.json) includes conversion, save, one isolated load, F lookup initialization and N paired mean builds with common average runtime for N batches. It excludes common preparation and interpreter startup. At 100 tasks F projects 362–395 ms vs B 437–619 ms. At 10000 the ordering varies. Single saves and uncontrolled filesystem cache limit these projections. The default R168 cost report reproduced unchanged.

## Replay

Xeon Platinum 8573C, uncontrolled clock, Python 3.12.14, NumPy 2.3.5, GCC 14.2.0, one CPU thread, integer operations, batch one. Rotated single timing per task includes simulated acquisition through validation and execution of 64 length-64 strings. B/F-prefixed files are isolated replays. Audit us matrices give minimum, median and maximum for build, execution and total. Ratio arrays give point and limits. Energy and external latency unmeasured. Prior inputs through R168 required.

```sh
tmp=$(mktemp -d)
bash scripts/run_r169.sh "$tmp/run"
python scripts/r168_cost.py "$tmp/run" --r169 > "$tmp/cost.json"
```
