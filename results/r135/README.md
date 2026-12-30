# R135 likelihood votes — UNCERTAIN

[Plan](../../research/R135.md), runner and audit 88082f9. Synthetic development, exact recoveries per 256, primary paired percentage points with 95% bootstrap intervals.

|Seed|Equal|Likelihood|Soft|Likelihood minus equal|
|---|---:|---:|---:|---|
|13501|169|171|176|0.78 [−1.95, 3.52]|
|13502|172|176|178|1.56 [−1.95, 5.08]|
|13503|182|188|186|2.34 [−0.78, 5.47]|

31 gains, 19 regressions, 718 unchanged. Despite higher exact counts, likelihood had slightly lower mean length-64 agreement in **every** block. Soft voting recovered 540 versus 535 likelihood and 523 equal, descriptive only. Retain equal votes for now. Median construction including answer simulation rose from 3.11–3.20 ms to 3.93–4.05 ms with likelihood. Recomputing mismatch counts and using int64 can contribute. No training. Same two-symbol DFA execution, 150–156 µs per 64 strings across block medians. Xeon Platinum 8573C, Python 3.12.14, NumPy 2.3.5, one thread, batch one, uncontrolled clock, rotated single measurements. Setup through R128 exclusions 4.087 s. Power and separate peak RAM unmeasured. Audit verified 2304 paths. Array fields follow R134 with likelihood as focal arm.

## Post hoc information limit

Assume a fresh uniform target among M distinct languages, independent policy randomness and n binary answers flipped independently with probability 1/20. No side channel from seeds, sampling order or task ID. Fix the policy coins. Each target and flip string determines a transcript, and given the target and transcript we can replay adaptive queries to recover the unique flips. Only one target can be correctly decoded per transcript. Thus at most 2^n target and flip pairs can succeed. At integer error count e from zero to n there are M times binomial(n,e) pairs, each of probability 19^(n−e)/(M times 20^n). Fill the available slots in increasing e for an upper bound, then average over policy coins. All quantities are dimensionless counts or probabilities.

For the 43,316 eligible targets this gives **at most 88.7731% expected exact recovery at 24 calls**, even allowing arbitrary adaptive binary questions. At least 34 calls are necessary for 99%, with no sufficiency guarantee. See bounds.txt for the full catalog too. This limits the observation channel, not the executor or agreement on individual strings. It does not bound a particular fixed pseudorandom sample. The script checks exact rational arithmetic against explicit small enumerations and both noise endpoints. Next test larger call budgets with matched acquisition.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
cc -O3 -shared -fPIC $d/r129.c -o /tmp/r135.so
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python $d/r135.py /tmp/r135.so /tmp/new135
python scripts/check_r135.py /tmp/new135
python scripts/dfa_answer_bound.py
```
