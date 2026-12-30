# R887–888 | Batching reverses the local speed result

[Sequential protocol](../../research/R887.md) · [Batch protocol](../../research/R888.md) · [Batch records](../r888/)

Use the fitted posterior for streaming acquisition on this workload.
If all 16 graphs can wait and a trained MLP is available, use vectorized
Boolean prediction for throughput. The reversal also occurs within
R888 on the same graphs. These are implementation results. Both methods
share the exact collision executor and only replace the uncertain
self-collision component. No strong teacher, RAM or real semantics verdict.

## Matched comparison

Each study has 12 independent training blocks. Both methods replay the
same 1,024 seven-type R854 tasks at .8 copy probability. Every block
tests eight panels per copy probability (0, .2, .4, .6, .8), 16 new
12-type graphs and supports per panel, 175 shared triples. Training
labels encode equivalent information. The fitted method assumes the
shared-copy family. The MLP learns five Boolean answers per type.
Accuracy is on repeated-type queries, averaged equally over rates and
blocks. Times are means of five-trial panel medians in microseconds
including bank compilation, probe features, acquisition and output masks.
The one-graph column is a cumulative first result, not a separate run.

|Study and arm|Accuracy %|First graph|16 graphs|
|---|---:|---:|---:|
|R887 cached midpoint|97.556|64.58|171.56|
|R887 fitted|98.321|82.15|339.37|
|R887 sklearn|98.235|236.22|1591.49|
|R887 dense logits|98.235|89.07|468.08|
|R887 split first layer|98.235|110.77|529.05|
|R888 cached midpoint|97.604|—|166.16|
|R888 fitted|98.284|—|322.25|
|R888 sequential dense|98.229|—|446.48|
|R888 batch with Python features|98.229|—|339.01|
|R888 vectorized batch|98.229|—|291.70|

Paired 97.5% seed intervals, faster comparator reselected in each draw.
Fitted minus neural accuracy **PASS** against −0.25 pp in R887
(+0.085 [−0.010, 0.178]) and R888 (+0.055 [−0.009, 0.125]).
Neither interval establishes superior accuracy. Fitted time savings at
16 uses against the 10% gate **PASS** sequentially (+27.50%
[26.14, 29.21]) and **FAIL** batched (−10.47% [−12.44, −8.56]).
Midpoint is faster but loses over 0.6 pp against neural on average.
The batch test includes no queue delay. The fitted implementation
still loops in Python. Next test a batch-native posterior on fresh
panels to separate algorithm cost from dispatch.

## Offline costs and verification

Median generation / fit / compilation ms for fitted were
12.55 / 0.90 / 0.12 and 12.83 / 0.82 / 0.10 respectively.
MLP generation / fit including features were 14.51 / 1015.05 and
13.50 / 1008.70. Optional split cache cost 0.17 / 0.16 ms and is
unused by vectorized inference. Five and six fits hit the 150-epoch
cap with convergence warnings. No refits. Assuming both satisfy the
application's quality requirement, full R888 upfront cost difference
of about 1.008 s divided by 30.55 µs saved per panel suggests roughly
33,000 panels per retraining to repay neural training. This mixes
median stage costs and mean online times and is only illustrative.
Shared sunk training removes that charge. No sequential payback here.

Runner commits 0a084a2f and 1429252e. Linux AMD EPYC 9V74 CPU 2,
uncontrolled clock, CPython 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0,
float64, integer masks, one BLAS thread. Runners assert every optimized
neural bit equals sklearn and save one copy of invariant outputs.
The checker regenerates inputs, enumerates posterior masses and
independently evaluates pair disjunctions, using saved neural rows.
Counts are repeated triples then midpoint, fitted and MLP errors.
Both compressed replays reproduced summary.json byte for byte.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for i in 887 888; do
  D=$(mktemp -d)
  cp results/r$i/{*.gz,meta.json} "$D"
  python scripts/check_r$i.py "$D"
  cmp "$D/summary.json" results/r$i/summary.json
  N=$(mktemp -d)
  taskset -c 2 python scripts/r$i.py "$N"
  python scripts/check_r$i.py "$N"
done
```
