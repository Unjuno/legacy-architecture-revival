# R282 · Classical selection beats a matched lightweight recurrence

**H3 PASS in the five-state synthetic setting. H2 FAIL. H1 NOT_RUN.**
All three blocks passed all five H3 gates. Over 49152 held-out words,
the catalogue-selected table D gained 5843 correct labels over S
(462 tasks better, 11 worse, 295 equal). Its mean resident speedup
was 3.67×. Both methods received identical 48–56 noisy answers.
D has no learned teacher dependency. This result does not demonstrate
transfer from a strong teacher.

|Route|Accuracy %|Mean µs / 64 words|Bytes per model|Exact languages /768|
|---|---:|---:|---:|---:|
|A first soft fit|82.082|45.825|220|unassessed|
|S best observed MSE of four|87.734|43.728|220|unassessed|
|H hardened S|85.866|11.921|11|281|
|D direct table|99.622|11.911|11|728|

|Block|D accuracy % interval|D minus S pp interval|D/S time interval|Median peak D/S KiB|
|---|---|---|---|---|
|28301|99.11–99.90|8.71–13.14|0.226–0.350|620/672|
|28302|99.40–99.98|10.66–15.23|0.220–0.326|620/672|
|28303|99.04–99.87|9.85–14.10|0.222–0.322|620/672|

S missed the 95% teacher floor even at the favorable interval endpoint
in every block. Hardening lost 918 correct answers (1.87 pp). H and D
use the same executor, yet differ by 6761 correct labels. Construction
matters. The catalogue encodes the known grammar and directs acquisition,
which favors D. The fitted baseline is a five-state differentiable
recurrence with a fixed optimization budget. This comparison cannot
establish dominance over arbitrary neural models. Next challenge D
with a strong compact voting teacher on the same observations, including
majority shortcuts. R264 suggests little serving headroom.

## Costs and uncertainty

Acquisition and direct construction averaged 8.294 ms including
initialization /768. S added 182.240 ms of summed worker elapsed time
per task for training and selection. H added another 52 µs. Three
concurrent workers completed training in 50.33 s wall time. Worker
elapsed times overlap and include contention. At 100 resident batches,
the additive projection is 9.49 ms for D and 194.91 ms for S. See
[cost projections](cost.json) for other reuse counts. These exclude
source compilation, process startup, loading fitted arrays, logging,
research checks and external answer acquisition. No energy measurement.

One pinned deployment CPU, uncontrolled clock, GCC -O3 contraction
off. FP64 Adam, FP32 soft inference versus byte indexing. ASCII
input through 64 labels for length-70 words, four rotated groups of
16 calls. Three fresh VmHWM measurements per route per block with
256 resident models. Peaks include process overhead and exclude
offline search and training. The complete native path is measured
with hot models. Timing outliers retained. Central 98.333% paired
task bootstrap intervals, 10000 draws per block. Training randomness
is conditional on these four restarts per task.

## Reproduce

Run `bash scripts/replay_r282.sh /tmp/new-r282` with assertions enabled.
[Protocol](../../research/R282.md) · [retry](../../research/R282_retry.md)
· [excluded first cohort](../r282/README.md) · [overlap](overlap.json)
· [host](meta.json) · [raw](runs.jsonl) · [scores](scores.jsonl)
· [gates](audit.json) · [gradient check](replay.json). Runner 57d036b.
Numbered NPZ files preserve parameters, errors and durations. Numbered
JSONL and peak files preserve all outputs, sample times and peak readings.
The first cohort failed the historical screen and contributes no scores.
All retry routes passed Python acquisition replay. Independent checks
recomputed fit MSEs, restart choices, predictions and exact languages.
R234 and R282 gate summaries reproduced byte for byte.
