# R233 · More evidence leaves fewer votes to compile

**H2 sweep UNCERTAIN** under [5290384](../../research/R233.md). No tested budget met both the 95% teacher floor and 2× resident speed target even at the aggregate point estimates. Four budgets remain statistically unresolved. This is a matched replay of 768 synthetic R232 tasks, with no independent confirmation or H1/H3 decision.

|Answers|Majority /768|Direct D %|Teacher A %|Compiled C %|A time / C time|Decision|
|---:|---:|---:|---:|---:|---:|---|
|40|316|90.125|92.110|91.770|1.975|FAIL|
|41|431|92.623|93.732|93.518|1.612|UNCERTAIN|
|42|501|94.071|94.777|94.409|1.864|UNCERTAIN|
|43|544|95.394|95.990|95.980|1.466|UNCERTAIN|
|44|595|96.224|96.686|96.655|1.521|UNCERTAIN|
|45|623|96.993|97.237|97.188|1.322|FAIL|
|46|635|97.367|97.817|97.770|1.451|FAIL|
|47|651|97.754|98.126|98.020|1.242|FAIL|
|48|661|98.041|98.317|98.277|1.103|FAIL|
|56|751|99.691|99.715|99.695|1.021|FAIL|

At 40, A improved on D in every block by the registered interval test, but missed absolute quality in all three. From 45 onward among tested budgets the speed gate failed across blocks. A dispatches directly to the leading table whenever it holds a strict majority, leaving little work to eliminate. At 56 just 17 tasks required further voting. The first aggregate teacher accuracy above 95% came at 43, where C recovered 512 languages exactly versus D's 519. Across all settings C's sampled accuracy was within one point of A, which alone does not prove transfer value.

All 44-answer bank bytes, compiled tables and outputs reproduced [R232](../r232/README.md). Its 1.34× measurement and FAIL stand. With interleaved budgets, three routes and three rotations here, speed was 1.52× and one block no longer excluded 2×. The data cannot isolate the timing cause. Do not choose a favorable run. Prefer D for inexpensive construction. A useful next comparison is a lightweight recurrent model given these same observations, including its fitting cost, to test H3 separately.

## Costs and audit

One 11-byte table serves C with no teacher call or attention. A holds 306 bytes. Across blocks and settings median peaks for 256 resident models were 624–628 KiB for C and 696–700 KiB for A. Shared index setup took 0.989 s. Generating the entire 56-answer path from a supplied 40-answer trace took 5.028 ms per task on average. This is shared replay work, not the acquisition cost at each budget. Prefix bookkeeping, imports and task generation are outside those measures. At 44, bank assembly averaged 0.145 ms and compilation another 1.388 ms. Resident inference averaged 17.765 versus 11.683 µs per 64 words. No quality-qualified break-even or energy claim.

[Audit](audit.json) includes task timing ranges, exact counts, per-block paired intervals and gate flags in order quality, gain, transfer, time ratio C/A, peak and payload. Intervals are central 98.75% within each setting, with no simultaneous guarantee over the sweep. [Raw records](runs.jsonl) store the 16-answer extension, timed groups in ns, packed banks and bit-packed outputs. [Scores](scores.jsonl) use mean ns per batch. Initial traces and gold are in [R232 tasks](../r232/tasks.jsonl). [Metadata](meta.json) includes offline process peak.

Run `bash scripts/replay_r233.sh "$(mktemp -d)/run"` from root. Linux x86 AVX2 and POPCNT, GCC 14.2.0, uncontrolled clock, single thread, signed 64-bit teacher weights, 64 length-70 ASCII inputs to labels. Three rotated groups of 16 calls per route and three fresh processes for peak. The checker matched scalar-mask shortlist digests to independently audited R232, replayed 768 active paths and verified 7,680 candidate banks, compilations and all three prediction streams. Reanalysis reproduced audit bytes.
