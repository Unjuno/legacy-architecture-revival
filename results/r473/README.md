# R473 · Single-reversal correction has a coverage cost

[Protocol](../../research/R473.md) f372e37 · [Collection](meta.json)
60a02ab · [Transcripts](runs.jsonl.gz) · [Audit](summary.json)
8b88129 · [Follow-up](../r474/README.md)

V verifies the R471 proposal as in R472. U uses exactly those
replies but installs the sole order within one disagreement, holding
on ambiguity or no match. Q chooses the three follow-up questions
by balancing surviving volume and uses U decoding. All reserve
the tenth query for a visible tie. Only three-field targets here.

|Law|V correct / wrong / held %|U|Q|
|---|---|---|---|
|Clean|100 / 0 / 0|100 / 0 / 0|0 / 0 / 100|
|One slot|13.33 / 0 / 86.67|23.33 / 0 / 76.67|80 / 0 / 20|
|Independent|64.13 / 1.10 / 34.77|67.45 / 1.70 / 30.85|26.54 / 5.45 / 68.01|
|Adjacent pair mixture|75 / 0 / 25|75.83 / 1.67 / 22.50|5 / 18.13 / 76.88|

H06 versus V passes only the single-slot comparison for both U
and Q. Only U passes the additional clean and single-error safety
requirement. Q holds all clean inputs. Its final histories have
384 singleton and 48 two-target classes under at most one flip.
The V/U histories have 112 singleton, 64 double, 16 triple and
48 four-target classes. Every compatible target can produce the
same adaptive history under some allowed error. A zero-wrong
decoder must hold on every nonsingleton. U achieves this ceiling.
The tie slot is unchanged on reversal. Thus each clean transcript
also occurs once in the single-slot census.

Q tracks candidates with zero or one errors using bit sets. For
each possible next reply, if r strict questions remain, each clean
candidate permits r+1 continuations with at most one reversal,
each damaged candidate permits one. Q minimizes the larger branch
volume. The sum is fixed, so minimizing absolute imbalance agrees.
This greedy rule does not prioritize clean installations.

## Data and reproduction

All 48 orders × 1024 masks. Bit zero is first. Rows contain order
index, mask and V/U/Q histories with decision index (−1 holds).
Each history contains sign triple and reply (0 loses, 1 ties,
2 wins). Summary weights are integers. Divide by n for probabilities.
Independent masks with k reversed positions carry weight 19^(10−k).
The burst law gives 30 units to clean and one to each of ten cyclic
adjacent pairs. Both laws give every slot a 5% reversal probability.
These are conditional censuses, with no sampling intervals.

```sh
python scripts/test_r472.py
OPENBLAS_NUM_THREADS=1 python scripts/r473.py /tmp/new473
python scripts/report_r473.py /tmp/new473
```

R472 census required. Python 3.12.14, NumPy 2.3.5 and sklearn 1.8.0
via R470. Xeon Platinum 8573C core 0, reported 2300 MHz unmanaged,
Python integer operations, one task per call. Median full census
seconds (range) V 1.548 (1.239–1.811), U 1.827 (1.653–1.966),
Q 3.676 (3.429–3.830). Index setup median 0.977 ms. Three randomized
passes including simulated replies, binding and history collection,
excluding serialization, audit and downstream use. No speed gate.

All passes matched. The initial audit incorrectly treated a reversed
verification reply as evidence for an alternative valid proposal.
V actually requires all three checks to favor its original proposal.
Corrected the audit before reporting. Archived R472 clean and single
decisions match. Independent tuple checks and repeat summary passed.
