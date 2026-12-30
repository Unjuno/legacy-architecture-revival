# R839–840 | An erased edge can make a training match misleading

[Design](../../research/R839.md) · [Support audit](../../research/R840.md) · [Summary](summary.json) · [Census](support.json)

R596 fresh replay recovered every complete-observation table with both
fit and direct generation. Here one of ten distinct-type observations is
unavailable. The other nine and a mask condition each predictor. The
fixed R595 compiler receives positive rules over five shapes. A hit means
at least one enabled pair among three distinct marker IDs, allowing
repeated shapes. These invented rules exercise collision mechanics only.
No language input, learned path recognition or KODIAK claim.

|Method|Exact table %|Hit accuracy %|Median build through 35 queries µs|
|---|---:|---:|---:|
|Global majority + fitted threshold|54.67|95.76|72.20|
|MLP all missing rules|25.08|93.98|153.29|
|MLP missing edge + fitted threshold|31.81|93.11|164.16|
|Fair coin + fitted threshold|50.17|95.04|67.31|
|Extra observation + fit|100|100|64.60|
|Gold injection|100|100|55.58|

**R839 FAIL.** Direct minus global hit accuracy −1.79 pp (crossed 95%
interval −3.81 to −0.21 pp). Raw paired outcomes across 50,225 queries
were 480 fixes, 1,129 regressions and 48,616 unchanged. These counts
weight labelled instances, whereas estimates weight families equally.
Replacing neural self rules with fitted ones increased exact recovery
but decreased hit accuracy. An OR can mask a wrong edge when another
pair fires. The extra observation repaired 2,822 misses without regressions.
Its acquisition cost is unknown, so this is a diagnostic.

**R840 PASS for a split effect.** Enumerating 2,870 masks gives 54.17%
family-weighted missing-edge accuracy for global majority versus 25.83%
for conditional training lookup. With nine bits known there are only
two completions. Orbit holdout excludes the true one from training.
Whenever a match exists (54.17% weighted mass), it therefore supplies
the wrong bit. The decoder agreed with this wrong match on 619/772
sampled supported cases. This association cannot establish its internal
strategy. All five fits hit the 100-epoch cap. A longer fit cannot
remove observational ambiguity, but could change the learned error.

Separately, 440 masked keys admit two final tasks. For each such key
even a predictor knowing the evaluation distribution loses at least
the smaller task mass on exact recovery, and that mass times the fraction
of disagreeing queries on hits. Summing gives ceilings of 91.67% exact
and 98.83% hit accuracy for the exhaustive family-weighted distribution.
The bounds use no predictions and are never passed to the decoder.
They do not explain the entire measured deficit. Next test a fresh
independent graph prior with held-out sizes and a permutation-equivariant
local decoder to isolate dependence on orbit exclusion.

## Costs and replay

CPU AMD EPYC 9V74, frequency uncontrolled, single pinned CPU, float64
training, integer rules, batch one table. Common data 12.01 ms, threshold
and majority fit 24.57 ms, neural data expansion 13.63 ms and median
training 994.77 ms per model. For N new tasks charge each shared cost
once or divide it by N per task, adding observed construction, compilation
and execution. Partial uses both fits. No model calls in the compiled
executor. Neural construction was slower and missed quality, hence no
demonstrated payback. No RAM, energy, human or external teacher comparison.
No new H1/H2/H3 verdict.

Runner d307bfa4. Versions and seeds in meta.json. Each row stores full
input x, hidden slot j, random bit, then per arm the 15 decisions, hit IDs
and three stage times in ns. Summary metrics are exact, hit, rule count,
edge accuracy. Timing rows are min/median/max across tasks with total
in column four. Assertions required. Preserve warnings even on success.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
python scripts/r596.py "$D/replay"
taskset -c 2 python scripts/r839.py "$D" 2>"$D/warnings.txt"
python scripts/check_r839.py "$D"
python scripts/check_r840.py "$D"
~~~

To audit archived predictions copy runs.jsonl and meta.json into a
fresh directory and run only the two checkers.
