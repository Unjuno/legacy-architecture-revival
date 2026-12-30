# R234 · A table beat the fitted recurrence, with an unresolved absolute floor

**H3 UNCERTAIN, secondary H2 FAIL, H1 NOT_RUN.** [Registration 45d4700](../../research/R234.md). All 768 R232 tasks received identical 44-answer transcripts. D used catalogue search. S used four fits of a five-state soft recurrence and selected the lowest training MSE. A used just the first fit. H hardened S by row argmax and acceptance threshold. The 49,152 length-70 test words are shared with R232.

|Route|Accuracy|Exact languages /768|Mean µs per 64|Bytes/model|
|---|---:|---:|---:|---:|
|A first fit|79.893%|unassessed|49.317|220|
|S selected fit|84.047%|unassessed|50.550|220|
|H hardened S|82.646%|158|13.387|11|
|D direct table|96.224%|559|13.826|11|

D improved sampled accuracy over S on 476 tasks, worsened it on 94 and tied on 198. The ratio of mean resident times was 3.66×. Median deployment peak for 256 models was 620 KiB for D and 672 KiB for S in each block. D passed the relative quality, time, payload and peak gates in every block. Two absolute quality intervals crossed 95%. Central 98.333% paired task intervals follow.

|Seed|D accuracy %|D minus S pp|D/S time|
|---|---|---|---|
|23201|95.26–97.79|10.02–15.09|0.231–0.339|
|23202|94.42–97.04|8.51–13.05|0.244–0.335|
|23203|94.89–97.42|10.79–15.79|0.208–0.303|

The S teacher failed the 95% floor in all blocks. Hardening lost 689 correct words. H and D use the identical discrete executor but differ by 6,674 correct words. The construction method matters even at fixed representation size. D receives no knowledge from S. Catalogue-directed acquisition, the known five-state grammar and short noisy observations restrict generalization. These results do not establish strong-teacher transfer.

## Cost and scope

[Cost projections](cost.json) reuse the historical R232 acquisition mean of 11.557 ms per task, including ranking and simulated active selection. Acquisition yields D directly. Four fits and selection added 107.932 ms per task averaged over blocks of 256. Hardening added 0.070 ms. At 100 batches, projected shared acquisition plus fit and serving was 12.94 ms for D and 124.54 ms for S. These projections mix sessions, exclude initial catalogue setup (3.610 s shared in R232), initial transcript generation and loading, and assume resident reuse. [Fit metadata](meta.json) is separate from deployment peaks. Energy unmeasured.

Keep D for this grammar. To separate search from transition arithmetic, next compare identical tables executed by direct indexing and an exactly equivalent one-hot recurrence, including a sparse implementation. Do not attribute learning differences to execution.

## Reproduce

Run `bash scripts/replay_r234.sh "$(mktemp -d)/run"` from root with [R232 records](../r232/README.md) present. GCC 14.2.0, uncontrolled Xeon Platinum 8573C clock, one benchmark thread. R173 Adam training uses float64 and 240 steps per restart. Native float32 recurrence with contraction disabled versus byte tables. Four rotated groups of 16 calls each from ASCII through 64 labels. Three fresh processes per route and block measured Linux VmHWM. Independent verification uses three workers after timing.

Numbered NPZ files retain all weights, MSEs, selections and durations. JSONL files include outputs, hardened tables and group times in ns. [Scores](scores.jsonl) store per-task accuracy and mean batch ns. [Audit](audit.json) includes task ranges and gate flags. [Replay](replay.json) records finite-difference errors. The checker regenerated all shortlists, active choices, fit errors and native labels. D predictions matched R232. Reanalysis of R187 and R234 reproduced audit bytes.
