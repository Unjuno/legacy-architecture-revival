# R879 | Delaying rebuilds did not recover the mixed cost

[Protocol](../../research/R879.md) · [Workload and calibration](../r877/README.md)

Mean session time in microseconds across 64 fresh seed blocks, median
of five Latin rotations within each panel. Each synthetic session covers
48 graphs with 175 requests each, including posterior selection, online
monitoring, compilation, updates and answers on prepared inputs.

|Low persistence|Retire|Wait 3|Wait 5|Frozen + guard|Wait 5 + guard|
|---|---:|---:|---:|---:|---:|
|0.2|1550|1646|1624|1724|1617|
|0.6|1562|1681|1627|1691|1642|
|0.9|1557|1453|1508|1460|1504|
|Equal mix|1556|1593|1587|1625|1587|

Both primary tests **FAIL**. Wait 5 with at least four graphs left
saved −2.00% vs retirement (97.5% interval −3.49 to −0.62%) and
+0.38% vs wait 3 (−1.13 to +1.77%). The horizon condition changed
bank use on just 0, 5 and 15 of 64 panels respectively. It can only
affect the final three graphs. At high persistence the extra wait
sacrifices useful work, while at low persistence even deciding whether
to rebuild requires ongoing sampling. The latter explanation needs a
monitor-only control. Retire is the lowest mean on this mixture.

The frozen 256-byte table from R877 seed 877001 required no refit or
online generator. Reading the full training metadata and extracting
it took 1.903 ms once, separate from shared panel training in meta.json
and original R877 calibration and fitting. It loses even before charging
these costs on the mixture. No teacher, RAM or semantic inference verdict.

Runner b73d8c37, AMD EPYC 9V74 CPU 2, Linux, uncontrolled clock,
CPython 3.12.14, NumPy 2.3.5, integer masks, float64 aggregation,
single session. Initial indentation error at 026812c0 occurred before
execution. All 4,800 timed session answers and decision traces checked.
Compressed replay reproduced summary.json byte for byte.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
cp results/r879/{*.gz,meta.json} "$D"
python scripts/check_r879.py "$D" && cmp "$D/summary.json" results/r879/summary.json
N=$(mktemp -d)
taskset -c 2 python scripts/r879.py "$N" && python scripts/check_r879.py "$N"
```

New timings vary. Compare arms within runs only.
