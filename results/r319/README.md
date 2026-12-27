# R319 · Short tiers account for most new coverage

[Protocol](../../research/R319.md) · [Raw](batches.jsonl) · [Summary](summary.json)
· [Host](meta.json)

Run `bash scripts/replay_r319.sh /tmp/fresh-r319` with results/r318
and results/r152. Conditional replay of R318 seeds 31801–3, with
12 batches of 32 tasks each. Same eight answer flips per task.
Every arm adds 33280 rows overall with equal totals in each batch.
F gives 64 rows to each task with at least that many available.
S distributes one per nonempty task in order on successive passes
until the budget runs out. P takes a prefix and U draws uniformly
within a task, preserving bank order. R samples uniformly over
all extra rows in the batch. Stored indices are zero-based within
the extra tier. Summary group arrays give total, covered and exact.

|Arm|Target present|Exact /1152|Word %|Policy ms|
|---|---:|---:|---:|---:|
|FP (R318 W)|1086|975|98.21|3.005|
|FU|1087|981|98.25|3.002|
|SP|1096|979|98.18|3.001|
|SU|1097|981|98.22|3.122|
|R|1082|977|98.16|3.156|

**H06 local UNCERTAIN.** SP gained eight exact and lost four versus
FP (+0.35 points). All 14 targets in previously ineligible short
tiers entered SP and six were recovered. Four targets previously
in the first 64 fell outside the redistributed prefix. Changes in
the questions also affected tasks already covered by the narrow bank.

**H03 local UNCERTAIN.** SU gained four tail targets versus SP
and lost three prefix targets, a net coverage gain of one (+0.09
points). Both registered contrasts have intervals crossing the
0.5 point threshold. Post hoc, summing inclusion probabilities
(sampled divided by available positions) gives expected coverage
1086.21 for FU, 1097.15 for SU and 1083.39 for R. These are
coverage expectations only. FU and SU selected equal numbers of
exact systems despite a ten-target difference in observed coverage.

The narrow R318 baseline already recovered 978 without additional
rows. No reliable advantage warrants switching. Next test whether
extra discriminatory queries restricted to tied finalists give
more benefit per unit cost than expanding the bank. Use new graphs.

Raw ns cover allocation, subsetting, vote preparation, eight local
queries and model validation. Excludes bank construction, inference
and evaluation. Single pinned CPU, unmanaged clock, NumPy integer
votes, one task per acquisition, no model calls. H1–3 NOT_RUN.
Scalar and vectorized independent checks verified 180 allocations,
46080 question choices, 5760 products and 737280 predictions.
