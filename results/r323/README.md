# R323 · Shorter initial traces and the cost of ambiguity

[Protocol](../../research/R323.md) · [Raw](tasks.jsonl) · [Summary](summary.json)
· [Transitions](transitions.json) · [Host](meta.json)

Run `bash scripts/replay_r323.sh /tmp/fresh-r323` with R152 and
R322 artifacts. Reuse all synthetic R322 keys and targets, seeds
32201–3. Regenerate the fixed panel and a nested random suffix
of 16, 12 or 8 observations. Each arm uses the R314 P partial
index, 1024 ordered candidates, minimum loss plus one cutoff and
R322 T with independent per-block credits. Dropped initial words
may be chosen later. No other arm supplies their answers.

Raw times in ns. One pinned CPU, unmanaged clock, integer AVX2
GCC -O3 and NumPy, batch one. Mean total charges one setup per
1024 tasks, observations, scanning and tier selection, adaptive
queries with local answers, credit accounting, model validation
and 128 scalar predictions. Excludes imports, test construction,
evaluation, cross-checks and logging. Modeled delay adds 1 ms per
serial answer. No learned calls or H1–3 comparison.

For each shorter trace append opposite labels in pairs on the
empty word. Each pair adds one mismatch to every machine. Subtract
this offset after the original 40-word scan and compare every
shortlist byte. The padded scans are validation only. All three
policies use their own real observation counts for acquisition.

## Results on 3072 paired tasks

Initial | Target in tier | Exact language | Held-out accuracy | Answers | Mean local ms | Mean modeled ms
---|---:|---:|---:|---:|---:|---:
40 | 2799 | 2600 | 98.36% | 144022 | 6.457 | 53.339
36 | 2750 | 2500 | 97.61% | 132610 | 6.787 | 49.955
32 | 2665 | 2367 | 96.70% | 121235 | 7.170 | 46.634

Independent checks passed for 9216 banks, stopping and credit
decisions, product comparisons and 1179648 predictions. One tie
went unfunded at 32 only. See summary for task ranges and medians.

H03 UNCERTAIN. Coverage fell 1.60 points at 36. Each paired 99%
interval overlaps the −1 point margin. H09 UNCERTAIN. All three
time ratio upper bounds were below 0.95 with modeled delay, but
exact recovery fell 3.26 points. Two blocks exclude acceptable
quality and the third spans −3.91 to −0.29 points. Keep 40.
A query accuracy drop under one point masks language errors.

Post hoc, 36 gained 45 and lost 145 exact solutions. Of the losses,
91 retained the correct candidate, 50 excluded it by tier and four
missed the shortlist. Increasing shortlist width alone leaves most
losses unexplained. Mean tier size grew from 72 to 102. Adaptive
work rose 0.636 ms, exceeding the 0.328 ms scan saving. Local time
increased. Serial delay must exceed roughly 89 microseconds per
answer just to break even on these means (extra local seconds
divided by 11412 saved answers), ignoring quality. No external
latency measured. Shared credits couple tasks within blocks, so
task resampling approximates uncertainty conditional on the ledger.

Next test replacing random observations with informative probes at
fixed reply count on fresh targets. Track selection losses separately
from coverage and charge probe choice to construction.
