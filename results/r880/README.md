# R880–881 | Can cheaper monitoring rescue rebuilding?

[Monitor protocol](../../research/R880.md) · [Bypass protocol](../../research/R881.md) · [R881 data](../r881/) · [R879 task](../r879/README.md)

On the equal mixture, retire after high churn. Monitoring has measurable
cost, but even supplying flags externally does not give the frozen rule
a 5% advantage. Stop optimizing this sensor alone for this mixture.

Means of session medians in microseconds on synthetic panels. Each row
covers 64 seeds, 48 graphs per session, 175 requests per graph. Compare
within studies only. Frozen uses R877 seed 877001's 256-byte table with
the R879 horizon check. Wait rebuilds after three observed lows.

|R880 persistence|Retire|Monitor only|Wait|Frozen|Frozen early exit|
|---|---:|---:|---:|---:|---:|
|.2|1594|1683|1720|1731|1691|
|.6|1645|1707|1819|1781|1770|
|.9|1646|1702|1541|1527|1540|
|Mix|1628|1697|1694|1680|1667|

**Overhead PASS** at +4.25% [2.04, 6.64] against a 2% threshold.
Monitoring keeps exactly the retirement trace but samples 16 positions
and updates decision state. Relative to monitoring, ordinary frozen
recovers 17.71 µs of 69.20 µs on average, including fewer scans while
active. Stopping at mismatch three preserves every frozen decision.
**Early exit FAIL** with −2.37% savings [−4.95, −0.11] vs retirement.

|R881 persistence|Retire|Wait supplied|Wait|Frozen|Frozen supplied|
|---|---:|---:|---:|---:|---:|
|.2|1688|1730|1772|1775|1757|
|.6|1683|1796|1820|1840|1792|
|.9|1693|1551|1572|1558|1517|
|Mix|1688|1692|1721|1725|1689|

**Both bypass tests FAIL.** Frozen supplied saved −0.05% [−2.14, 1.97]
vs retirement and 2.07% [0.03, 4.09] vs frozen. Intervals throughout
are paired 97.5% bootstrap intervals on mixed contrasts. The .9
subgroup saved 10.39% vs retirement before preparation, descriptively.
This does not establish superiority to the simpler wait policy.

Only the current flag is read on inactive steps. Precomputing all 47
flags cost 84.45 µs mean per panel (median 60.32, range 51.59–729.97).
Charging once per session brings supplied frozen to 1773.36 µs on
average, above ordinary frozen. This diagnostic includes unused flags.
It is neither a lower bound nor an estimate of a native metadata feed.
Online timers include posterior, monitoring or lookup, compilation,
patching and answers. Model loading and shared training are in meta.json,
original table fitting in R877. No online generator, teacher or RAM test.
Next compare against wait on independently identifiable stable workloads
before attributing gains to learned structure.

## Reproduction

Linux AMD EPYC 9V74 CPU 2, clock uncontrolled, CPython 3.12.14,
NumPy 2.3.5, single session, integer masks and float64 statistics.
Runner revisions 1db8632d and 30fcd16a respectively. For new timings
use the corresponding runner revision in a separate checkout because
R881 extends shared dispatch. For archived verification use current
checkers. Both compressed replays matched byte for byte, checking
answers and traces across 9,600 timed sessions.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for i in 880 881; do
  D=$(mktemp -d)
  cp results/r$i/{*.gz,meta.json} "$D"
  python scripts/check_r$i.py "$D"
  cmp "$D/summary.json" results/r$i/summary.json
done
# New timing example with current dispatch
N=$(mktemp -d)
taskset -c 2 python scripts/r881.py "$N"
python scripts/check_r881.py "$N"
```
