# R235 · Following one occupied state removes most of the timing gap

[Registration 9d7b7c7](../../research/R235.md) · [primary audit](audit.json) · [repeat](repeat/audit.json). All routes matched [R234 D](../r234/README.md) on 49,152 length-70 words from 768 tasks. The same learned functions gave 96.224% accuracy and 559 exact languages. No learning, H1, H2 or H3 decision here.

|Route|Bytes|Mean µs /64|Repeat µs /64|Median peak KiB range, primary|D at least twice as fast|
|---|---:|---:|---:|---:|---|
|D state-major direct|11|12.170|12.325|624–628|reference|
|M dense float32|220|47.331|45.989|676–680|PASS|
|S sparse full state|11|33.498|32.800|624|PASS|
|K sparse occupied coordinate|11|13.638|13.692|624–628|FAIL|
|B eight interleaved direct|11|4.633|4.202|624|diagnostic|

Each symbol selects a five-by-five matrix with one unit entry per row. Starting at state zero, a one-hot row vector stays one-hot by induction, even when multiple rows share a destination. M multiplies all entries using the R187 vector kernel. S stores just the column per row and scatters five components. K indexes only the occupied row. K and D require one transition lookup per character with different memory layouts. Thus the direct speed advantage over M and S does not extend to a specialized sparse implementation. These conclusions require deterministic transitions. The continuous R234 fit is outside this equivalence.

B evaluates eight independent words together without changing input layout. Its 2.63× primary speedup over D shows that scheduling matters within a single algorithm. This is a batch result. A fair transfer comparison must also optimize the teacher's majority path and compare against an interleaved direct control before claiming a new advantage.

## Measurement and checks

Xeon Platinum 8573C, uncontrolled clock, one thread, GCC 14.2.0 -O3 with floating-point contraction off. ASCII through 64 labels via ctypes, five rotated groups of 16 calls. Integer paths validate table indices online. The dense kernel trusts converted weights. [Raw samples](runs.jsonl) contain group ns and hex labels. [Metadata](meta.json) includes runtime versions. Conversion stages averaged 27.95 µs for loading and validation, 40.07 µs more for symbol-major layout, then 62.48 µs more for dense expansion. These Python costs are offline. Three fresh processes per route and block loaded 256 models each. No energy measurement. The audit gives task min, median and max, throughput, and 98.333% paired task intervals per block. D/S upper bound approached 0.50 in the last block in both runs. Repetition on the same host does not measure hardware variation.

Run `bash scripts/replay_r235.sh "$(mktemp -d)/run"` from root. The primary benchmark and peak checks completed before the initial wrapper stopped because the test script was still being written. Tests and analysis then ran separately on the unchanged benchmark. A complete [second execution](repeat/) reproduced every label and every decision. Both passed 105 exhaustive short-word batches including empty inputs and merging transitions, plus 90 malformed-symbol checks.
