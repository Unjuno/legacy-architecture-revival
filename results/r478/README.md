# R478 · Best attainable posterior on a single transcript

[Protocol](../../research/R478.md) 2a4de4c · [Code](../../scripts/r478.py)
0e9803e · [Independent checks](../../scripts/check_r479.py) d278204

**Nine-question impossibility FAIL.** With completely free strict
questions, the best nine-answer transcript has only 0.22468%
conditional error. Eight questions cannot reach 1%. This is an
existence result. A system accepting only one rare transcript is
far from the R477 60% correct adoption goal.

|Strict comparisons|Multisets|Minimum posterior error %|
|---:|---:|---:|
|6|18564|4.21447|
|7|50388|2.38816|
|8|125970|1.00847|
|9|293930|0.22468|
|10|646646|0.12252|
|11|1352078|0.05326|

## Reduction

Assume 48 uniformly likely strict signed lexicographic orders,
three visible fields, independent reversal probability 1/20 and
an uninformative tie check. Condition on a path of any adaptive
strategy and any proposed order. Selection probabilities of the
questions given the history are common to all targets and cancel.
Keep this path's questions fixed. Replacing any answer disagreeing
with the proposal by an agreeing answer cannot increase any
rival-to-proposal likelihood ratio. Each rival either predicts the
same answer or loses a factor of 361 in that ratio. This replacement
is a relaxation of the given strategy, attainable by asking those
fixed questions regardless of previous answers.

Rename and orient the coordinates so the proposal is ascending
index priority with all positive directions. This permutes the
uniform set of orders. Negating a comparison and its answer
preserves likelihood. There are 13 nonzero ternary patterns up
to negation. Products commute, so multisets suffice. For n probes
a rival with m matches has weight 19^m and the proposal has
weight 19^n after canceling the common denominator. If W sums
rival weights, error is W/(W+19^n). The cap holds iff 99W <= 19^n.
The bound is monotone with budget since an extra agreeing answer
cannot hurt. Signed 64-bit sums suffice even at 11 probes.

## Replay

```sh
OPENBLAS_NUM_THREADS=1 python scripts/r478.py /tmp/new478
gzip -n /tmp/new478/*.i64
```

CPython 3.12.14, NumPy 2.3.5, CPU integer enumeration. Each JSON
contains the first minimizing witness. Compressed little-endian
int64 files store W for every multiset in Python combinations with
replacement order, using ternary patterns in ascending order before
the zero triple. Run the R479 checker on repository archives. No
Monte Carlo, real semantic or deployment performance claim.
