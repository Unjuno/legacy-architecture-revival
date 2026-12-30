# R892–893 | Linear answers and executable cutoffs

[Encoding protocol](../../research/R892.md) · [Conversion protocol](../../research/R893.md) · [Conversion data](../r893/) · [R891 controls](../r891/README.md)

A linear head with a categorical representation met the local accuracy
margin. The 10% latency target failed. For one graph per support, keep
the five Boolean predictions if small evidence violations are acceptable.
When evidence must be respected, clip the first positive degree to the
feasible interval. The more expensive least-squares conversion corrected
the same number of errors.

## R892 | Examples versus encoding

The shared R854 generator supplies 128 or 1,024 tasks of seven types
per training block. Smaller sets are exact prefixes. Each type has
three signed probes among five positions. Compare the five signed
coordinates with a one-hot vector over 40 legal patterns. Append the
within-task mean in the same basis. Fit five ridge outputs (alpha 1,
intercept, Cholesky), then precompute local and context contributions.
All four arms use the same two 40 by 5 float64 tables (3,200 bytes
excluding keys) and threshold scores above 0.5. One-hot encoding
allows arbitrary local pattern scores while retaining additive context.

|Arm|Repeated accuracy %|Panel µs|Offline fit ms|
|---|---:|---:|---:|
|Midpoint|97.516|174.46|—|
|Fitted posterior|98.288|252.54|1.01|
|Signed 128|97.797|243.50|1.88|
|Signed 1024|97.873|242.33|10.78|
|One-hot 128|98.040|246.80|2.84|
|One-hot 1024|98.210|244.99|18.84|

Paired 98.75% intervals for four registered endpoints:

* Encoding at 1,024 **PASS** +0.337 pp [0.270, 0.403].
* Eightfold data increase on signed inputs **UNCERTAIN** +0.076 pp
  [0.013, 0.137] against +0.10 pp. Fixed alpha also changes relative
  regularization with sample count.
* One-hot 1,024 vs fitted **PASS** −0.078 pp [−0.169, 0.006] against
  −0.25 pp. Speed **FAIL** +2.99% savings [−1.26, 6.88].

Offline fit includes linear feature preparation. Generation medians in
table order excluding midpoint were 13.41, 1.67, 15.73, 1.72 and
15.34 ms. Fitted caches took 0.330 ms summed medians, linear projection
0.032–0.048 ms. Shared legal keys assumed available.

## R893 | Same scores, different execution

Fresh blocks. First maps the five predictions to the first hit or six.
Clip enforces all signed probes. Nearest enumerates feasible monotone
patterns implicitly by cumulative squared loss. Moving a cutoff past
a degree replaces target one by zero, increasing loss by twice the
dimensionless score minus one. Independent replay enumerates candidates
explicitly and checks the chosen minimum.

|Arm|Repeated accuracy %|Panel µs|Fixed / broken vs direct|
|---|---:|---:|---:|
|Midpoint|97.562|166.15|—|
|Fitted posterior|98.242|239.59|—|
|Direct Boolean|98.196|222.98|—|
|First|98.196|226.67|0 / 0|
|Clip|98.197|234.46|5 / 0|
|Nearest|98.197|325.47|5 / 0|

Of 92,160 predicted rows none were nonmonotone, but four first-hit
cutoffs contradicted evidence. Clip **PASS** vs direct at −0.05 pp
margin (+0.00096 pp, 97.5% interval [0, 0.00386]). Sparse flips make
this interval fragile. **FAIL** at 5% savings (−5.15% [−8.19, −2.57]).
Generation, fit, score compilation and bounds preparation medians
were 14.02, 18.80, 0.046 and 0.024 ms. No evidence for universal
monotonicity. Next test whether repeated reuse of the same support
repays conversion when graphs change.

## Replay

Runners a4b44696 and 5981da9f. Linux AMD EPYC 9V74 CPU 2 uncontrolled
clock, CPython 3.12.14, NumPy 2.3.5, sklearn 1.8.0, float64, single
BLAS thread. Each study uses 12 independent blocks with 40 panels
each across five equal copy rates. Panel times average five-trial
medians including bank compilation and 175 answers on each of 16
graphs with fresh evidence. Accuracy averages blocks and rates, only
repeated triples. Synthetic collision logic stays fixed. No real
semantic, peak memory or teacher inference verdict. Raw times are ns.
Summary counts are repeated triples then errors in arm order. Runners
check compiled Boolean parity with ridge. Checkers replay pairwise
answers and posterior masses. Both compressed summaries reproduced.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for i in 892 893; do
  D=$(mktemp -d)
  cp results/r$i/{*.gz,meta.json} "$D"
  python scripts/check_r$i.py "$D"
  cmp "$D/summary.json" results/r$i/summary.json
  N=$(mktemp -d)
  taskset -c 2 python scripts/r$i.py "$N"
  python scripts/check_r$i.py "$N"
done
```
