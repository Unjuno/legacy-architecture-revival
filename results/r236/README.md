# R236 · Interleaving crosses 2× in the mean, with uncertainty in every block

**H2 UNCERTAIN** under [d13c0e9](../../research/R236.md). On [R232](../r232/README.md) models and inputs, C averaged 4.361 µs per 64 labels. Taking the fastest teacher mean per block gave 9.441 µs, or 2.165×. All three paired time intervals straddled the required C/teacher ratio of 0.50. There is no new accuracy evidence. Teacher gain over D remained uncertain throughout and the second block could not establish the teacher floor. H1 and H3 were not retested.

|Block|Fastest teacher|C/teacher [98.75%]|Teacher peak KiB|C peak KiB|
|---|---|---|---:|---:|
|23201|I|0.444 [0.339,0.627]|700|628|
|23202|I|0.536 [0.386,0.769]|700|632|
|23203|P|0.414 [0.300,0.586]|700|628|

|Route|Accuracy %|Mean µs / 64|Majority (595)|Unresolved (173)|Bytes|
|---|---:|---:|---:|---:|---:|
|D direct minimum|96.224|4.455|4.288|5.029|11|
|I eight-lane teacher|96.686|9.796|4.608|27.641|306|
|P hybrid teacher|96.686|9.754|4.582|27.542|306|
|A prior adaptive teacher|96.686|15.185|12.306|25.085|306|
|C compiled table|96.655|4.361|4.408|4.198|11|

D, C and both new majority paths use [R235 B](../r235/README.md). With no majority, I accumulates signed votes for eight words until remaining weight cannot change any label, resolving ties with the first candidate. P uses R200 paired symbols and stops each word separately. P and A use the same unresolved kernel. Their different subgroup timings illustrate scheduling noise. The block minimum is a conservative comparison, not a deployable routing policy.

C lost 15 of 49,152 labels net against the teacher. It gained 212 correct words over D but recovered 547 whole languages versus 559. D and C share a kernel. Prefer D for exact recovery. R232 measured 11.557 ms shared acquisition, 0.791 ms bank construction and 1.519 ms additional compilation per task. These historical costs are excluded from resident timings. A conditional calculation at 1,519 µs divided by about 5.08 µs saved per batch gives roughly 300 batches to amortize compilation against the teacher. Quality gates remain unresolved. No validated break-even or latency claim for single inputs.

## Reproduce and audit

From root run `bash scripts/replay_r236.sh "$(mktemp -d)/run"`. Linux Xeon Platinum 8573C, uncontrolled clock, one thread, GCC 14.2.0 -O3, CPython 3.12.14, NumPy 2.3.5. Byte transitions and signed 64-bit votes. Same ASCII length-70 words through labels, 16 calls per rotated group, five groups per route. Numbered JSONL files store outputs and group ns. Peak files record three fresh processes per route loading 256 models. [Audit](audit.json) records task ranges, bootstrap intervals and R232 gate order. All labels matched the independently verified R232 outputs. Dispatch tests passed 248 non-majority and 130 majority cases. Reanalysis reproduced audit bytes. [Initial wrapper failure](../r236_invalid/README.md) preceded all timing.

Next test a fresh population at a fixed observation budget with a stronger unresolved teacher kernel and independent timing repetitions. Repeating timing alone cannot resolve the teacher's accuracy gain.
