# R328 · What does a correct history repair?

[Registration](../../research/R328.md) · [Raw probabilities](tasks.jsonl)
· [Summary and intervals](summary.json) · [Post hoc legality](legality.json)
· [Host and loss curves](meta.json)

Run `bash scripts/replay_r328.sh /tmp/new-r328` with R327 retry
artifacts. Synthetic replay of 1344 tasks, 448 per fit. Refit the
30 edge heads from archived float32 data with the same ten epochs,
batch 128, one pinned CPU, unmanaged clock. All 30 reached the
iteration limit. No latency comparison. Fit curves and both
original conditions reproduced exactly. Independent suffix
feasibility checks verified 67200 choices. Scalar execution and
product checks verified 172032 blank predictions and 1344 languages.

Each letter specifies the prefix source, G generated or T true.
The first feeds the classifier and the second determines legal
next states in breadth-first order. Every decision reads frozen
histories. Mixed choices need not form a legal table together.

Condition | Correct edges | Fixed vs GG | Broken vs GG
---|---:|---:|---:
GG | 34.16% | 0 | 0
TG | 44.22% | 1863 | 511
GT | 40.38% | 836 | 0
TT | 45.13% | 1987 | 513

Both local H06 diagnostics PASS. Classifier substitution gained
10.06 points and grammar substitution 6.22. All six conditional
99% lower bounds exceeded two points. Gains overlap. The joint
gain was 10.97 points, 5.31 below their sum. Post hoc, generated
legality excluded the target on only 26 of 13440 decisions.
GT recovered none of those 26. All 836 repairs therefore came
from removing competing choices while the target was already legal.
Merely widening the legal set has very little room on this trajectory.

H10 local UNCERTAIN. Blanking learned prefix features and rolling
out fresh grammar decisions raised word accuracy from 59.84%
to 60.36%. Each block interval crossed the one-point threshold.
No blank table recovered the exact language. This arm reuses the
observation-only mask predicted in R327. No true prefix is available
in deployment. Retain indexed construction. Next test whether a
small beam ranked by observed path consistency can remove wrong
competitors without privileged history, against equal-width learned
ranking and a classical search. H1–3 remain open.
