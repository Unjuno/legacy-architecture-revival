# R877–878 | When should a retired query bank be rebuilt?

[Prospective pilot](../../research/R877.md) · [Post-run diagnostic](../../research/R878.md)

On synthetic R868 collision queries, keep the posterior and executor fixed.
Only the decision to rebuild the compiled bank changes. Each panel has
48 graphs with 175 Boolean requests each. Seven low revisions (4 changes)
precede 4–12 high revisions (64 changes), then a Markov tail. The row
parameter is the probability of staying low given low. High switches to
low with probability 0.5. Policies receive neither parameter nor phase.

Mean of five-trial panel medians in microseconds, 64 paired seeds per row.
Includes posterior construction, online sensing, compilation, updates and
answers on prepared streams. Lower is better.

|Persistence|Permanent retirement|Wait three|Count|Five-step proxy|Cost labels|
|---|---:|---:|---:|---:|---:|
|0.2|1800|1874|1972|1853|1977|
|0.6|1797|1911|1932|1895|1955|
|0.9|1743|1688|1677|1662|1594|
|Equal mix|1780|1825|1860|1803|1842|

**R877 FAIL on both comparisons.** Savings against retirement were
−3.48% (97.5% paired seed interval −7.21 to −0.32%), against proxy
−2.15% (−5.55 to +0.70%). Both upper endpoints miss +5%.
At 0.9 the descriptive saving against retirement was 8.57%, about
149 microseconds per panel. This subgroup cannot establish overall success.

The active bank retires on change 17. Permanent retirement then skips
monitoring. Other policies sample 16 spaced positions and treat at most
two changes as low. Count uses R876 transition counts. Proxy and cost
compile the same eight-bit observation history into 256-byte tables
with no online model calls. Their training targets differ.

In 32 calibration streams the first positive median net saving occurred
at four low steps (+1.61 microseconds, after −15.42 at three). The
direct calibration arm still monitors. A terminal high and a 16-step
cap approximate future costs. This is no universal threshold.
Of cost's 84, 219 and 196 returns respectively, 84, 170 and 66 lasted
under four observed graphs, including end truncation. Short runs are
consistent with wasted construction but do not isolate monitoring cost.

Calibration took 2.296 s including stream preparation and logging.
Rolling training for both tables together took a median 13.88 ms per seed.
See meta.json for individual offline times including common training.
Even zero offline charge does not recover the mixed online deficit.
No energy, peak RAM, strong teacher or semantic transfer assessment here.
H1–H3 remain undecided by this test.

**R878 FAIL.** Free hindsight selection by true rate chooses retirement,
retirement and cost. It saves only 2.80% across these recorded panels.
Selecting separately after seeing each panel's timings saves 8.90%,
including timing noise. Neither selector is deployable. This rules out
5% from rate-only selection on this matrix, leaving within-session
changes open. Next test whether deferring compilation until a measured
remaining-use threshold beats retirement on fresh streams.

## Replay

Runner bb606467, Linux AMD EPYC 9V74 CPU 2, uncontrolled clock,
CPython 3.12.14, NumPy 2.3.5, integer masks and float64 aggregation,
one session at a time. From repository root, verify the compressed
calibration and session records without replacing archived results.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
cp results/r877/{*.gz,meta.json} "$D"
python scripts/check_r877.py "$D" &&
python scripts/check_r878.py "$D" &&
cmp "$D/summary.json" results/r877/summary.json &&
cmp "$D/headroom.json" results/r877/headroom.json
```

For new timings replace the copy with
`taskset -c 2 python scripts/r877.py "$D"` in a fresh directory and
run both checkers without cmp. Calibration and decisions can change.
The initial verifier incorrectly excluded count pairs whose sum exceeded
32. Correcting it to check each coordinate separately restored agreement
without changing the runner or observations.
