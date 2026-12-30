# R239 · Four questions for unresolved votes

[Protocol e56fe69](../../research/R239.md) · [raw records](runs.jsonl) · [paired analysis](audit.json) · [environment](meta.json)

**H06 UNCERTAIN** on the fixed R237 replay. At 44 answers, 208 of 768 teachers lacked a strict majority. Four active versus four uniform questions added 439 correct predictions on their 13,312 test words (+3.30 pp). Task accuracy improved on 90, fell on 23 and tied on 95. Every interval excludes zero. The second fails to establish the registered one-point benefit.

|Block|Unresolved|Active minus random pp [95%]|
|---|---:|---:|
|23701|74|3.53 [1.82, 5.41]|
|23702|69|3.17 [0.91, 5.50]|
|23703|65|3.17 [1.71, 4.78]|

|Policy|Compiled accuracy on 208|Exact /208|Targeted accuracy on 768|Exact /768|Still unresolved among 208|
|---|---:|---:|---:|---:|---:|
|B stop|90.61%|34|95.69%|515|208|
|R uniform|92.94%|56|96.33%|537|183|
|A active|96.24%|130|97.22%|611|55|
|W weighted|96.86%|133|97.39%|614|69|

R draws with replacement. A separates the leading two candidates and balances the first 16. W minimizes absolute signed likelihood margin on all 511 possible questions using R188 weights. Each policy updates losses after every answer. The original 1,024 candidates, independent 5% flip positions, 256 compilation probes and 64 length-70 tests stay fixed. A and W change only the question rule. W improved over A on 32 tasks and hurt 19. Its 83-word advantage is exploratory.

**H03 diagnostic.** Targeting uses 832 extra calls. Uniformly allocating four active calls to the same number of tasks within each block gives 96.38% expected overall accuracy versus 97.22% targeted. This expectation weights each task's potential improvement by its inclusion probability. Extending everyone costs 3,072 calls and yields 98.19% for A. The gate misses some useful opportunities. All tasks were extended experimentally to measure these counterfactuals.

On the targeted A policy the direct table reached 97.12%, teacher 97.23% and compiled table 97.22%. As more votes become strict majorities the teacher can also skip work. No H1–3 transfer or speed decision follows. Next test W against A on fresh tasks with native selection, measuring total construction and deployment. Retain the fixed population, including initially confident errors.

## Costs and reproduction

Shared Python vote matrix preparation averaged 14.318 ms per unresolved task. Mean selection including simulated labels, bank packing and compilation respectively took 0.097, 0.136 and 5.809 ms for R, 0.450, 0.114 and 1.716 ms for A, and 0.616, 0.083 and 2.142 ms for W. Compilation skips imitation probes on majority. R could avoid full matrix preparation. Equal call count does not equalize compute. These diagnostic costs exclude the original R237 path, rescanning to replay it, and deployment. No real observation latency or energy measurements.

Run `bash scripts/replay_r239.sh "$(mktemp -d)/run"` from root. GCC 14.2.0, Xeon Platinum 8573C, uncontrolled clock, single thread, AVX2 integer scan, NumPy integer voting, native grouped deployment in batches of 64. Raw outer keys denote policies, inner D/A/C fields count correct words for direct, teacher and compiled models. Independent scalar-mask replay verified 768 tasks, 2,304 question extensions and 3,072 banks, selections and scores. Reanalysis matched byte for byte.
