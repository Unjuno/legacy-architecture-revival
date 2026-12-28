# R400 · Perfect training recovery does not transfer

[Registration](../../research/R400.md) · [Workers](meta.json) · [Fresh tasks](tasks.jsonl.gz)
· [Exhaustive audit](panel_audit.json) · [Certificates](bounds.jsonl)
· [Training](fits.json) · [Predicted tables](predictions.jsonl.gz) · [Intervals](summary.json)

Run `bash scripts/replay_r400.sh /tmp/new-r400` from a full checkout.
Panel ae96973, fits 21ca114. Fresh synthetic seeds 40001–3 ×128
after excluding 90,893 historical graphs. R395 acquisition, 48 noisy
answers and 1024 retrieved candidates. All 384 ordered banks and
canonical optima matched independent R177 enumeration. R395 H recovered
348/384 languages (90.63%). Prior catalogue coverage is intentional.

## Exact language recovery

M uses bank marginals and length weights. E adds the 511 signed
answer coordinates scaled from the training split as in R398. Both
inherit the same catalogue information. Means over seeds 39701–3.

|Epochs|M train %|M fresh %|E train %|E fresh %|
|---:|---:|---:|---:|---:|
|10|44.90|42.01|54.91|39.58|
|40|90.54|89.84|95.21|87.67|
|100|91.22|89.58|100.00|87.24|

At 100 epochs E recovered every training graph in all three fits.
On fresh tasks it recovered 335, 334 and 336, down from 338, 335
and 337 at epoch 40. M recovered 345 at epoch 40 in each fit.
The fresh data support a larger generalization gap with auxiliary
answers. Extra training was insufficient to improve generalization.
The pattern is consistent with overfitting. The historical training
logs mix acquisition policies and different graph distributions,
so the experiment cannot isolate memorization as the sole cause.

## Registered decisions

Central 98.4% intervals from 10,000 paired draws of 16-task cohorts
within evaluation seed. Average fits by task before resampling.
Training accuracies are fixed, so uncertainty excludes resampling
the training set and new model seeds.

* E minus M increase in train-minus-test gap at 40 epochs +6.84 pp
  [5.02, 8.92], PASS at +1 pp.
* M minus E fresh accuracy at 40 epochs +2.17 pp [0.35, 4.25],
  UNCERTAIN at +1 pp.
* E fresh gain from 40 to 100 epochs −0.43 pp [−1.65, 0.69],
  FAIL at +1 pp.

Keep M for learned decoding and R395 H as the classical control.
Next test whether residual corrections learned only on ambiguous
bank outputs add recoveries without sacrificing confident winners.

## Reproduction and scope

Training uses 1920 R396 logs. All 2304 training and evaluation graphs
were distinct. Three independent refits per seed and input start
from the same initialization at horizons 10, 40 and 100. Loss prefixes
matched and six epoch-40 parameter sets reproduced R398 exactly.
All 18 fits hit their iteration limit with convergence warnings.
Each NPZ stores W,V,b,c for a float64 575–64–55 MLP. Predictions
are [fit ID, split, task key, table hex]. Independent replay checked
all 41,472 tables via exhaustive bank votes, greedy constrained
decoding and product equivalence. Structural equality and language
equivalence agreed on every comparison.

Linux Xeon Platinum 8573C CPU 0, uncontrolled 2300 MHz snapshot,
Python 3.12.14, NumPy 2.3.5, sklearn 1.8.0, Adam batch 64,
GCC 14.2 -O3 AVX2 POPCNT acquisition, batch one, one thread per
process. Three shuffled native repeats. Offline fitting overlapped
the separate panel audit. Fit times include training only and decode
times use whole-split batches. No speed, power or teacher claim.
