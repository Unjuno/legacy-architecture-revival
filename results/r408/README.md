# R408 · A panel-specific ceiling for monotone reranking

[Protocol](../../research/R408.md) · [Host and fits](meta.json) · [Trials](tasks.jsonl.gz)
· [Audit](audit.jsonl) · [Summary](summary.json) · [Post hoc cases](limits.jsonl)

Run `bash scripts/replay_r408.sh /tmp/new-r408` from a full checkout.
Collection 83258b8. Reuse R407's graph-disjoint splits and 48 replies.
R385/388/389/390/392 supply 1920 synthetic training tasks. 797 have
gold and at least one alternative in the eligible bank, yielding 4054
gold/alternative pairs before mirroring. Each bootstrap fit draws 1920
tasks with replacement. The R404 replay has 384 tasks, seeds 40401–3.

## Results

|Method|Exact /384|Long correct /49152|Wins / losses vs C|Estimated panel seconds, median [range]|
|---|---:|---:|---:|---:|
|C calibrated loss|349|48752|0 / 0|1.204 [1.200,1.205]|
|P pairwise logistic|349|48747|0 / 0|1.445 [1.436,1.446]|
|N known noise|349|48747|0 / 0|1.449 [1.437,1.452]|

Each count holds for all three fits or timing blocks. P preserves
C successes but adds none. N has privileged true flip probabilities.
R407 L recovered 346,347,346 and global H recovered 350.
H06 local **UNCERTAIN** per registration. P minus C is zero with
a degenerate interval. P minus L +0.694 pp [−0.868,2.431] crosses
the 1 pp target. Central 97.5% paired intervals use 10000 draws of
16-task cohorts within evaluation seed after averaging fixed fits.
These intervals do not resolve performance on new distributions.

## Why changing the weights cannot repair these failures

Order eligible rows with C first and then by bank index. The three
features are nonnegative counts of disagreements on words of length
0–6 and 7–8, and calibrated loss in thousandths of the stored integer
cost. Maximization breaks score ties within 1e-10 by that order.
The registered per-task diagnostic allows arbitrary ordering of
distinct feature vectors. It can reach at most 356 exact recoveries,
compared with 371 if any eligible row can be selected.

A post hoc test tightens the bound. For each of C's 35 errors:

* 13 gold tables are outside the eligible set.
* 15 have the same vector as an earlier wrong table.
* 7 have an earlier wrong table with no larger value in any
  coordinate and a smaller value in at least one.

Any score nonincreasing in each coordinate assigns the earlier
competitor at least the gold score. Even a tie favors that competitor
or another earlier table. Thus **349 is attained and optimal on this
panel for this monotone class**. The conclusion uses canonical minimal
tables and the fixed tie rule. It excludes neither richer features nor
different observations. All fitted coefficients were negative. The
diagnostic uses gold only after inference. It does not establish a
population ceiling. Next test additional independent evidence within
collision groups before attempting another fit on these summaries.

## Costs and verification

One Xeon Platinum 8573C core 0, uncontrolled 2300 MHz snapshot,
Python 3.12.14, NumPy 2.3.5, sklearn 1.8.0, GCC 14.2 -O3. Integer
loss, float64 regression, batch one. Preparation including reads
2.936 s shared, fits 22.52, 6.78 and 6.32 ms. A single fit bears
full preparation if used alone, or about 7.7 ms per task over 384
tasks. Three coefficients use 24 payload bytes. There is no measured
online saving to amortize. Estimates combine R404 H historical
calibration, setup and acquisition (median 0.875 s), coefficient load
for P, and sums of median build and 128-word execution times over
three shuffled repetitions. Python feature extraction affects timing.
Excludes corpus creation, audit, external waits, power and peak RAM.

Independent vectorized costs, scalar scores, product equivalence and
scalar execution checked all 10368 trials and split disjointness.
Raw records are [seed, repeat, arm, table hex, label hex, build ns,
execute ns]. Deployment uses an 11-byte DFA only. No H1/H2/H3
decision or teacher speed claim.
