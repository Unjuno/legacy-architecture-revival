# R894–895 | Reuse and safe cutoff projection

[Reuse protocol](../../research/R894.md) · [Safety protocol](../../research/R895.md) · [Single-use study](../r892/README.md)

**Reuse did not establish a speed payoff.** Keep the Boolean table for
latency on this workload. When support consistency is required, clip
monotone cutoffs under noiseless probes. Check monotonicity before
extending the guarantee to arbitrary outputs.

## R894 | Synthetic integrated timings

Both forms acquire one set of 12 rules and compile one bank of 175
triples per panel. Only the graph changes. Cumulative µs, mean of
five-trial panel medians, including setup. Setup also includes bank
construction. Accuracy is mean repeated-triple accuracy at 128 uses
with rates and blocks weighted equally.

|Arm|Setup|1|4|16|64|128|Accuracy %|
|---|---:|---:|---:|---:|---:|---:|---:|
|Direct Boolean|105.86|114.83|133.86|209.86|528.40|955.41|98.2031|
|Degree-indexed Boolean|109.95|118.36|136.83|214.47|535.60|967.35|98.2031|
|First hit|116.24|124.60|144.60|222.33|534.03|952.80|98.2031|
|Clipped|127.80|135.43|155.15|231.87|545.52|972.34|98.2053|
|Fitted posterior|127.68|136.01|156.19|233.15|551.30|979.83|98.3435|

Clip vs direct accuracy **PASS** at −0.05 pp, difference +0.00212 pp
[0, 0.00783]. Savings vs faster Boolean **FAIL** at 5%, −1.77%
[−3.26, −0.09]. Paired 97.5% seed intervals, 10k draws. The first-hit
point estimate crosses direct at the last prefix only. It lacks the
consistency guarantee. No extrapolation beyond 128.

Two of 5,760 first-hit cutoffs changed. All 90 fixes among 4,232,576
repeated queries came from two panels at .8 copy probability. Seed
894003 panel 4 changed type 4 from 1 to 2 (83 answers), seed 894004
panel 1 changed type 2 from 5 to 6 (7 answers), zero-based indices.
These clustered changes make population estimates fragile. Median
offline ridge generation, fit, projection and bounds took 21.30,
15.84, 0.046 and 0.021 ms. Posterior generation, fit and both caches
took 17.98, 0.92 and 0.39 ms (summed cache medians).

## R895 | Finite diagnostic after R894

A repeated triple has one repeated type. Its result is a fixed cross
hit OR the test that integer degree 0..11 reaches the cutoff 1..6.
Noiseless probes constrain the cutoff to an integer interval containing
truth. Clamping any proposed cutoff moves it toward truth without
passing truth. A previously correct degree decision therefore stays
correct. A cross hit forces true in both versions. This covers every
monotone five-bit output with the fixed degree-zero and degree-six
boundary conventions. The census found zero harms in 8,640 cases.

For arbitrary Boolean rows the first-hit reduction itself can lose
information. **FAIL** with 230 harms in the 46,080-case Cartesian
product. Concrete witness from census.json: true cutoff 3, probe
degrees 1, 3, 4, predictions 10000. Feasible cutoffs are 2 and 3.
First hit 1 clips to 2. Give vertex 0 only neighbors 1 and 2 and
query (0,0,0). At degree 2 the raw answer is correctly false and the
clipped answer incorrectly true. Census frequencies are not graph
probabilities. Next test enforcing just the observed logical implications
while preserving unconstrained predictions under noisy model outputs.

## Reproduce

Runner 0d464545, Linux AMD EPYC 9V74 CPU 2, uncontrolled clock, CPython
3.12.14, NumPy 2.3.5, sklearn 1.8.0, float64 and integer masks, one
BLAS thread. R894 has 12 training blocks, 480 panels and 61,440 graphs.
The checker refits ridge, checks the posterior by enumeration and
independently evaluates triples. Archived replay matched byte for byte.
Counts by rate give repeated queries, errors in arm order, fixes,
regressions and changed cutoffs. No strong teacher or peak RAM test.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
cp results/r894/{*.gz,meta.json} "$D"
python scripts/check_r894.py "$D"
cmp "$D/summary.json" results/r894/summary.json
python scripts/check_r895.py "$D/census.json"
cmp "$D/census.json" results/r894/census.json
N=$(mktemp -d)
taskset -c 2 python scripts/r894.py "$N"
python scripts/check_r894.py "$N"
```
