# R882–883 | Does prior stability justify generating the rebuild rule?

[Integrated protocol](../../research/R882.md) · [Shared costs](../../research/R883.md) · [R883 records](../r883/) · [Task](../r880/README.md)

Keep the simple wait-three rule if routing by history. Neither test
supports a 5% gain from replacing it with the R877 seed 877001 table.
All results concern synthetic query-bank management, with unchanged
answers. They do not evaluate semantic accuracy or teacher parity.

Each panel gets an independent 32-step history at its latent persistence.
Only counts are visible. Require at least eight transitions starting low
and at least 80% remaining low. Accepted panels use the indicated
rebuilding policy, others permanently retire after the first high.
R882 admitted 0/64, 0/64 and 57/64 by increasing persistence. R883
admitted 0, 2 and 57 respectively. Stationarity and pre-existing exact
logs are strong assumptions. Real collection and drift costs are unknown.

Mean microseconds per 48-graph session, equally weighted regimes.
Intervals are paired 97.5% seed bootstraps on frozen routing savings.

|Study|Retire|Route wait|Route frozen|vs retire|vs route wait|
|---|---:|---:|---:|---|---|
|R882 integrated|2018.70|1950.23|1926.01|4.59% [2.54, 6.59] UNCERTAIN|1.24% [−1.36, 3.87] FAIL|
|R882 shared execution only|2018.70|1986.91|1988.50|descriptive|descriptive|
|R883 shared plus selection|1757.86|1735.82|1732.04|1.47% [0.25, 2.63] FAIL|0.22% [−0.93, 1.34] FAIL|

R882 includes history scanning, dispatch, posterior, compilation, updates,
monitoring and answers on prepared panels. At .2 every routed decision
was retirement yet frozen routing averaged 1905 vs 1993 µs. This warns
against interpreting the whole mixed difference as policy benefit.
R883 recombined R882 unconditional medians with recorded actions, then
tested fresh panels with identical actions sharing one executor measurement
plus separately timed median scan and selection. These sums omit cache
interactions. R883 sham scan plus retirement averaged 1777 µs and repeat
retirement 1776 µs. On admitted R883 panels shared routed costs were
1636 vs 1624 µs (wait vs frozen). Selection limits aggregate gains.

No generator calls at runtime. Table loading, common training and log
synthesis are recorded separately in meta.json and raw rows. Original
fitting and calibration are in R877. Even excluding those costs the
increment misses target. No RAM or energy comparison. Retire this
policy optimization for this mixture. Next target the generated knowledge
itself with a fixed executor and a matched lightweight supervised control.

## Replay

Runners 2c467df0 and 3156bf35. Linux AMD EPYC 9V74 CPU 2, uncontrolled
clock, single session, CPython 3.12.14, NumPy 2.3.5, integer masks and
float64 summaries. Five Latin rotations then ten randomized repeats per
arm respectively. All 14,400 executor sessions checked against reference
answers and trace reconstruction. Both compressed replays matched.
R883 also reads archived R882 for its retrospective row.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for i in 882 883; do
  D=$(mktemp -d)
  cp results/r$i/{*.gz,meta.json} "$D"
  python scripts/check_r$i.py "$D"
  cmp "$D/summary.json" results/r$i/summary.json
  N=$(mktemp -d)
  taskset -c 2 python scripts/r$i.py "$N"
  python scripts/check_r$i.py "$N"
done
```
