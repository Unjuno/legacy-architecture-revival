# R889–890 | Batching the posterior and the neural control

[Matched batch protocol](../../research/R889.md) · [Shared alphabet countertest](../../research/R890.md) · [Countertest data](../r890/) · [Earlier reversal](../r887/README.md)

R888 compared scalar posterior loops to a vectorized MLP. On R889's
fresh panels those implementations again favor the MLP (324.22 vs
290.36 µs). Batching both changes the ordering. Within R889 the new
posterior uses 236.71 µs and matches every scalar cutoff and answer.
Thus R888's ordering is sensitive to implementation.

## Computation and controls

For each of 40 legal probe rows and six possible shared cutoff values,
store the probability of compatible cutoffs and the conditional
probability of a cutoff at most each degree 1 through 5. For each
graph multiply compatibility probabilities over 12 types to weight
the six shared values under a uniform prior. Contract each conditional
CDF with these weights and take the first degree reaching half the
total mass (fallback six, same tie tolerance as R854). This uses
positive noise and conditional independence given the shared value.
There are 1,440 float64 entries (11,520 bytes excluding indexing).
R890 also precomputes both halves of the MLP input transform on the
same alphabet and averages the projected context before tanh.
Its extra two 40 by 16 arrays use 10,240 bytes excluding keys and
model. These counts do not establish peak memory parity.

Both studies use 12 independent training blocks, 1,024 shared synthetic
tasks per fit, 480 test panels, 16 changing graphs per panel, and 175
shared triples. All methods pay observation encoding, bank compilation
and evaluation. Times are means of panel medians over five shuffled
trials. Accuracy covers repeated triples only, equally weighting blocks
and five copy rates. Both arms retain the classical collision executor.

## Results

|Study|Midpoint µs|Scalar fitted µs|Batch fitted µs|Vector MLP µs|Other MLP µs|
|---|---:|---:|---:|---:|---:|
|R889|167.87|324.22|236.71|290.36|337.13 Python features|
|R890|173.33|341.15|258.43|315.05|269.03 lookup|

R889 midpoint / fitted / neural accuracy was 97.597 / 98.252 /
98.216%. R890 reached 97.492 / 98.212 / 98.121%. Paired 97.5%
intervals resample entire blocks 10,000 times and reselect the faster
neural mean. Fitted minus neural accuracy **PASS** at −0.25 pp in both
(+0.036 [−0.019, 0.095] and +0.091 [0.012, 0.174] pp).
Savings against the faster MLP **PASS** in R889 at 18.48%
[16.64, 20.44] but **FAIL** the 10% target in R890 at 3.94%
[1.86, 5.88]. Compare within runs. With shared alphabet optimization
the classical method retains a small measured edge and much cheaper
fitting. The evidence does not support a large inherent speed advantage.

Median offline times in ms, R889 / R890. Classical synthetic supply
13.15 / 13.28, fit 0.89 / 0.88, probe cache 0.11 / 0.11 and panel
table 0.16 / 0.17. Neural supply 13.93 / 14.27 and feature construction
plus training 1021.38 / 1216.67. R890 projection took 0.035 ms using
the legal keys from the shared grammar. Six / nine neural fits hit
the 150 iteration cap with warnings. No retraining on test results.
Inputs are resident. No real language, strong teacher or RAM verdict.
Next test whether a smaller supervised model can retain quality while
removing the remaining latency gap on new blocks.

## Replay

Runners 9ca612c5 and 9c8add67. Linux AMD EPYC 9V74 CPU 2, clock
uncontrolled, one BLAS thread, float64, CPython 3.12.14, NumPy 2.3.5,
scikit-learn 1.8.0. Runners check scalar vs batch and neural bits
against sklearn before storing one copy. Counts in summary are repeated
queries followed by midpoint, fitted and neural errors. Checkers
regenerate inputs and independently verify posterior and triple results.
Compressed replay matched for R888–890. Additional tests cover all
40 rows in homogeneous and mixed contexts at six copy probabilities.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python scripts/test_r889.py
for i in 889 890; do
  D=$(mktemp -d)
  cp results/r$i/{*.gz,meta.json} "$D"
  python scripts/check_r$i.py "$D"
  cmp "$D/summary.json" results/r$i/summary.json
  N=$(mktemp -d)
  taskset -c 2 python scripts/r$i.py "$N"
  python scripts/check_r$i.py "$N"
done
```
