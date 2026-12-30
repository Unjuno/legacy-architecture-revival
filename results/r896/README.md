# R896–897 | Repair only logically determined outputs

[Protocol](../../research/R896.md) · [Fresh comparison](../../research/R897.md) · [R897 data](../r897/) · [Implementation](../../experiments/faustus_minimal/partial_repair.py)

For trustworthy probes and the small signed ridge model, compile the
forced bits. This improved repeated-triple accuracy in both studies.
For the strong one-hot model, only three rows changed per study and
no evaluated query changed. Neither result establishes that reducing
training data eightfold reliably meets a 0.10 pp margin.

## Why this handles nonmonotone predictions

Enumerate cutoffs 1 through 6 disagreeing with at most the allowed
number of the three signed observations. Override a Boolean prediction
at degrees 1 through 5 only if all remaining cutoffs agree there.
Keep the original bit otherwise, including on empty candidate sets.
If truth is in the candidate set, every overridden bit is correct.
A repeated triple has at most one distinct self pair. Its other
disjuncts are exact cross hits, so this operation cannot introduce
a wrong answer. No monotonicity of the learned row is required or
guaranteed. In the R895 witness degree two is unresolved and remains
false. The result is a Boolean table, not necessarily one cutoff.

[Census](census.json) over all 32 predictions, six truths, ten probe
subsets, 12 degrees and both cross flags. With corrupted observations
include the clean case and each single flip. Frequencies are not
population estimates.

|Observation / allowed errors|Cases|Fixed|Harmed|Safety|
|---|---:|---:|---:|---|
|Clean / 0|46080|4032|0|PASS|
|Up to one / 1|184320|8064|0|PASS|
|Up to one / 0|184320|8640|2016|FAIL|

For example with true cutoff one, the degree-one observation falsely
negative and degrees two and three positive, assuming clean data forces
degree one false. Query a degree-one vertex three times with a correct
positive model bit and it becomes wrong. The robust case is a logical
census only. Timings below assume clean probes. No noisy ridge results.

## Matched synthetic panels

Use R892 features and ridge training. For each legal probe row compile
forced local scores to positive or negative infinity. The context term
is finite and the only consumer thresholds at 0.5. These values are
not calibrated probabilities. Retain unforced scores. Both paths use
the same executor, 40 by 5 local and context float64 arrays and no
online model calls outside the compiled lookup and arithmetic.

|Arm|R896 accuracy %|R896 µs|R897 accuracy %|R897 µs|
|---|---:|---:|---:|---:|
|Midpoint|97.632|186.13|—|—|
|Fitted posterior|98.351|271.12|—|—|
|Signed 128|97.872|262.85|97.817|225.48|
|Signed 128 repaired|98.234|267.98|98.116|225.02|
|Signed 1024|—|—|97.898|225.93|
|One-hot 128|—|—|98.044|225.14|
|One-hot 1024|98.236|265.80|98.211|224.31|
|One-hot 1024 repaired|98.236|266.21|98.211|221.56|

R896 signed repair vs raw **PASS** +0.363 pp [0.277, 0.455].
Time overhead **UNCERTAIN** +1.95% [−3.50, 8.07] against 5%.
Of 92,160 signed rows 4,712 changed and nonmonotone rows fell from
443 to 21. Fixed 1,928 queries with zero harms. R897 changed 3,755
rows, reduced nonmonotone rows from 337 to 21 and fixed 1,594 queries
with zero harms. The gain over raw in R897 is descriptive.

R897 signed 128 repaired vs one-hot 1024 raw **UNCERTAIN** −0.095 pp
[−0.163, −0.035] at −0.10 pp margin. Time overhead **PASS** +0.32%
[−2.11, 2.99]. Summing median offline stages gives about 4.13 ms
for the small package (1.86 generation, 2.02 fit, 0.039 projection,
0.202 repair) vs 31.16 ms (16.13, 14.99, 0.043). Same grammar assumed
available. Pilot repair medians were 0.180 and 0.268 ms. Test next
whether repairing one-hot 128 closes the remaining gap on fresh blocks.
No strong teacher, RAM or real semantic evaluation here.

## Verification

Runners 728a94ad and 768482e5. Linux AMD EPYC 9V74 CPU 2, uncontrolled
clock, CPython 3.12.14, NumPy 2.3.5, sklearn 1.8.0, single BLAS thread.
Each study has 12 independent training blocks and 480 panels of 16
graphs with 175 queries each. Mean panel medians over five shuffled
orders include acquisition, bank compilation and execution. Repeated
accuracy weights five copy rates and blocks equally. Intervals are
paired 97.5% whole-block bootstrap intervals. Compare within studies.
Raw times are ns. Summary stats per signed and one-hot pair give
nonmonotone before, changed rows, nonmonotone after and corrected
queries. Runners check direct ridge parity. Checkers independently
derive forced bits from feasible bounds and replay triple masks.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python scripts/census_r896.py | cmp - results/r896/census.json
for i in 896 897; do
  D=$(mktemp -d)
  cp results/r$i/{*.gz,meta.json} "$D"
  python scripts/check_r$i.py "$D"
  cmp "$D/summary.json" results/r$i/summary.json
  N=$(mktemp -d)
  taskset -c 2 python scripts/r$i.py "$N"
  python scripts/check_r$i.py "$N"
done
```
