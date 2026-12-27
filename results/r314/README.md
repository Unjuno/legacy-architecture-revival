# R314 · Exact composition reduces adaptive index setup and memory

[Protocol](../../research/R314.md) · [Paired runs](runs.jsonl) · [Analysis](summary.json)
· [Host](meta.json)

Run `bash scripts/replay_r314.sh /tmp/fresh-r314` with R152 panel
and R313 tasks present. Requires Linux, AVX2, POPCNT and the R313
Python dependencies. Synthetic replay of 24 sequences of 16 distinct
tasks, eight sequences per R313 block, alternating order, one fresh
fork worker per arm per sequence. One pinned logical CPU, clock
unmanaged, GCC -O3 C++17 integer AVX2, batch one task. No training,
model calls or attention in the measured pipeline.

For each graph F stores all 511 endpoints through length eight.
P stores 31 endpoints through length four, 80 entries describing
the 16 four-symbol suffixes from each of five states, and 24
direct panel entries including duplicates. With a leading one
before a word's bits, shifting right four gives the prefix code
and the low four bits select the suffix. The prefix endpoint
chooses one of five suffix results. Thus P is exact within this
domain. Both reuse R222 scoring and R297 adaptive selection.

|Mean per sequence or scan|Full F|Partial P|
|---|---:|---:|
|Index bytes including P lookup map|84723248|24276524|
|Worker peak KiB|194884.83|135816.00|
|Setup ms|528.37|111.15|
|Scan ms|4.40|3.77|
|One task including setup ms|543.14|123.47|
|Four tasks including setup ms|568.33|151.86|
|Sixteen tasks including setup ms|667.45|234.81|

**H09 engineering PASS.** P/F index capacity ratio 0.287. Paired
99% setup ratio intervals by block were [0.179,0.208],
[0.194,0.293] and [0.194,0.237]. Capacity counts vector storage
plus P's map. Linux VmHWM also includes inherited Python state,
source data and buffers. Raw ns cover library load and setup once,
then observation, retrieval, eight interactive local replies,
model validation and 128 scalar length-70 predictions per task.
Excludes imports, fork, input loading, test generation, interprocess
transfer, offline checks and teardown. Scan includes input and
shortlist conversion. The 2.84-fold cumulative ratio at 16 tasks
is descriptive and includes startup. No steady-state or teacher
speed claim. H1–3 NOT_RUN.

All 384 ordered shortlists matched byte for byte before recording
digests. Both arms reproduced R313 A questions, replies, selected
indices, models and predictions (97.85% word accuracy, 310 exact
languages). Independent scalar traversal checked 82104925 endpoints
across 160675 graphs and 511 words. This replay reuses a fixed
panel and does not remove exponential graph growth. Next test
whether the panel cache itself pays for its space on fresh tasks,
including longer warm sequences and an uncached suffix control.
