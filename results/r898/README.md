# R898–899 | When categorical repair has little leverage

[Prospective comparison](../../research/R898.md) · [Conditional diagnostic](../../research/R899.md) · [Repair semantics](../r896/README.md)

At 128 tasks prefer signed features with logical repair in this
synthetic mixture. The categorical model already rarely conflicts
with the evidence. Repair cannot address most of its remaining errors.
The signed comparison is descriptive. Do not claim eightfold data
substitution from this experiment.

## R898 observed results

|Training and representation|Repeated accuracy %|Panel µs|Rows changed|Queries fixed|
|---|---:|---:|---:|---:|
|Signed 128|97.852|221.37| | |
|Signed 128 repaired|98.192|220.06|8287|3609|
|Categorical 128|98.068|223.28| | |
|Categorical 128 repaired|98.070|217.58|41|20|
|Categorical 1024|98.197|220.27| | |
|Categorical 1024 repaired|98.197|218.66|3|0|

No regressions. Both encodings use identical nested training examples
and the same finite lookup at execution. The signed model often needs
forced-bit correction. Its larger improvement reverses the uncorrected
ranking. Across 184,320 rows per arm, only 41 categorical 128 rows
changed, leaving little opportunity for downstream improvement.

Repaired categorical 128 vs raw categorical 1024 **UNCERTAIN** at
−0.10 pp with −0.127 pp [−0.191, −0.063]. Online overhead **PASS**
at <=5%, −1.22% [−2.92, 0.55]. These are paired 97.5% whole-block
bootstrap intervals, 10k draws. The time interval includes zero.
Summed median offline stages including shared grammar preparation
(0.108 ms) were about 4.59 ms vs 29.99 ms respectively. The smaller
model used 1.69 ms generation, 2.57 ms fit, 0.037 ms projection and
0.190 ms repair. The larger used 14.25, 15.58 and 0.044 ms before
repair. Signed 128 repaired took about 3.73 ms in total.

## R899 conditional expectation, not measured errors

Condition on the actual graphs, supports and queries, disclosing the
true copy probability to the diagnostic. For each of six possible
shared cutoffs, multiply the compatible probability masses across
types. Normalize these products as latent weights. For each repeated
type compute the weighted conditional probability h of a degree hit.
A cross hit has zero risk. Otherwise a positive answer costs 1−h in
expected errors and a negative answer costs h. Choosing the smaller
cost gives the Bayes error for that query. Linearity permits summing
even when queries share a cutoff.

On 1,061,616 repeated queries the conditional minimum was 17,418.42
expected errors vs 20,679.90 for repaired categorical 128. The share
**84.23% FAIL** falls below the proposed 90%. At copy rates .6 and
.8 the excess was 1,048.8 and 1,215.9 expected errors, together about
69% of the gap. Repaired signed 128 had 19,515.13 expected errors.
These totals pool queries rather than equally weighting rates as in
R898. The gap includes privileged rate information. It is not a
guaranteed attainable improvement. Next test whether fitting a shared
copy prior from only 128 tasks closes this high-dependence gap.

## Reproduce

R898 runner 3df8b712, Linux AMD EPYC 9V74 CPU 2, uncontrolled clock,
CPython 3.12.14, NumPy 2.3.5, sklearn 1.8.0, float64 and integer masks.
24 independent blocks, 960 panels, 16 graphs per panel with 175
queries. Mean panel medians include encoding, bank compilation and
execution over five shuffled trials. Accuracy equally weights rates
and blocks. No teacher, RAM or real semantic test. Summary counts
are repeated queries then errors in arm order. Stats per pair give
nonmonotone before, changed rows, nonmonotone after and fixed queries.
Runners check direct ridge parity. Replay independently verifies
repair, triple answers and all realized error counts. The risk checker
also compares against full joint enumeration for two types. Archived
summary and risk replay matched byte for byte.

```sh
set -e
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
cp results/r898/{*.gz,meta.json} "$D"
python scripts/check_r898.py "$D"
python scripts/check_r899.py "$D" "$D/risk.json"
for f in summary risk; do cmp "$D/$f.json" results/r898/$f.json; done
N=$(mktemp -d)
taskset -c 2 python scripts/r898.py "$N"
python scripts/check_r898.py "$N"
python scripts/check_r899.py "$N" "$N/risk.json"
```
