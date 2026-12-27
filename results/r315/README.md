# R315 · Fixed panel storage versus on-demand composition

[Protocol](../../research/R315.md) · [Paired timings](runs.jsonl) ·
[Tasks](tasks.jsonl) · [Scores](scores.json) · [Summary](summary.json)
· [Host](meta.json)

Run `bash scripts/replay_r315.sh /tmp/fresh-r315` with R152 and the
R313 exclusion archives plus R313 tasks. Fresh five-state synthetic
graphs, seeds 31501–3, excluding 25185 canonical transitions.
Each block runs all six method orders on six disjoint sequences
of 64 tasks. A fresh fork worker builds one index for each sequence
and method. One pinned CPU, clock uncontrolled, integer AVX2 POPCNT
GCC -O3 and Python/NumPy, one request at a time. No training,
teacher or generator calls. H1–3 NOT_RUN.

N composes suffixes on demand using 111 columns per graph.
P adds 24 direct panel columns including duplicates of short
prefixes. F stores all 511 endpoints. All use R222 scoring and
R297 eight-question adaptive selection. Raw ns include loading
the native library and index construction once, then 40 initial
observations, ordered retrieval, query selection, local oracle
answers, validation and 128 scalar length-70 predictions per task.
Excludes fork, imports, test generation, cross-worker data transfer,
audit, logging and teardown. Linux VmHWM includes inherited Python
memory and output buffers. Capacity measures retained native
vectors and partial layout lookup map. Warm means positions 2–64,
including acquisition and reconstruction on every task.

Task records store the shared transcript, model and output once.
The runner compares full ordered shortlist bytes across methods
before saving their digests. Each step lists question ID, noisy
answer and selected bank index. Accuracy uses held-out words.
Exactness uses product traversal over all strings.

## H09 local UNCERTAIN

|Arm|Index MB|Mean peak KiB|Setup ms|Warm scan ms|Warm pipeline ms|16 total ms|64 total ms|
|---|---:|---:|---:|---:|---:|---:|---:|
|N|20.42|140397|108.61|3.57|7.11|239.73|568.83|
|P|24.28|144200|103.20|3.26|6.95|229.95|553.08|
|F|84.72|203037|527.74|4.10|8.12|689.19|1056.71|

N saved 3858432 bytes (15.89%) relative to P. Mean warm pipeline
time increased 2.27%. The paired 99% interval for N/P was
0.966–1.079, crossing the 1.05 limit. The observed difference
in setup has no separate statistical gate. Worker variation and
only 18 paired sequences limit precision. P remains the default
when space permits. N preserves function under a tighter index
budget, with unresolved latency cost. The P/F cumulative ratio at
64 is descriptive and includes setup. No general speed guarantee.

All 1152 tasks yielded identical ordered lists, transcripts,
models and predictions. Independent checks verified 55296 noisy
observations, 147456 predictions and 82104925 endpoint values per
partial layout. Word accuracy was 98.13%, with 967 of 1152
languages exactly reconstructed. The other 185 failures persist
across layouts. Next diagnose whether the correct language was
excluded by the initial loss cutoff, missed after adaptive replies
or tied at final selection before further storage optimization.
