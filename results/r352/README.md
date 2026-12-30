# R352 · A held-out flip check missed useful question policies

[Protocol](../../research/R352.md) · [Calibration records](meta.json) ·
[Traces and banks](tasks.jsonl.gz) · [Analysis](summary.json) ·
[Post hoc decisions](diagnosis.json)

Run `bash scripts/replay_r352.sh /tmp/new-r352` with R351 archives
and prerequisites on AVX2/POPCNT Linux with GCC/G++, Python, NumPy,
SciPy and scikit-learn. Collection commit 097504e. Three blocks of
256 fresh synthetic five-state machines, seeds 35201–3. Six paired
conditions per graph. Each calibration cohort covers 16 graphs.
The 48 cohorts per condition are the bootstrap units.

H flips replies with probability .01 through length six and .09
above. V reverses those rates. U uses .05 throughout. Calibration
simulates 16 or 64 independent flips at each length 0 through 8
(144 or 576 total), sharing uniforms across channels and budgets.
Only the simulator needs the true schedule. Each path gets the
same 36 initial answers, 1024 candidates and 12 adaptive probes.
Final selection always uses the current per-length counts. Changing
budget can thus change final selection even for L.

* L chooses by disagreement alone. C applies per-length reliability
  from smoothed counts as in R350.
* P fits a decision stump predicting flip probability from length.
  It searches eight cuts by squared error, then compiles the two
  rates to R350 question factors.
* G learns a split and a constant on half the calibration data.
  It uses the refitted P path if the split beats the constant on
  the other half. Otherwise it uses L. Routing uses no task labels.

## Exact recoveries per 768 tasks

Condition | G enables P /48 | L | C | P | G | G charged ms
---|---:|---:|---:|---:|---:|---:
H64 | 35 | 642 | 709 | 706 | 688 | 8.163
V64 | 34 | 704 | 712 | 709 | 709 | 8.106
U64 | 7 | 674 | 671 | 667 | 673 | 8.316
H16 | 18 | 643 | 689 | 703 | 672 | 8.236
V16 | 17 | 702 | 704 | 707 | 702 | 8.156
U16 | 8 | 671 | 673 | 671 | 671 | 8.053

H06 at 64 samples per length, paired 99% intervals in points:

* H **PASS**. G−L +5.99 [3.26, 8.85], 53 gains and seven losses.
* V **UNCERTAIN**. +0.65 [0.13, 1.43], six gains and one loss.
  The interval crosses the +0.5 practical threshold.
* U **PASS** for the one-point tolerance only. −0.13 [−0.52, 0],
  one gain and two losses. Sparse discordance limits inference.
* Equal channel mixture **FAIL** for improvement over both P
  (−0.52 [−1.61, 0.39]) and C (−0.95 [−2.39, 0.35]).
  Neither interval supports a general claim that G is worse.

Post hoc, G declined P in 13 H64 cohorts. In eight of those, P
would have helped, and in five it tied, a net missed 18 recoveries.
In U64 the same fallback saved six. Validation on flip predictions
does not directly measure the value of an adaptive question. Prefer
simple current counts for the tested mixture. H16 suggests pooling
may be useful with few samples, but that budget was descriptive.

## Costs and limits

Pinned Xeon core, unmanaged clock, GCC -O3 AVX2 integer scoring,
Python scalar execution, batch one. Randomized path and condition
order. Raw ns include acquisition, validation and 128 length-70
queries. Costs add index setup per 256 and calibration per 16.
G combines measured validation and selected path times, adding
refitting only when used. No G-specific wall timer. Excludes imports,
compilation, storage, fixture generation and test scoring. An 11-byte
DFA serves each task with zero generator calls. No power, peak RAM,
real-data or H1–3 claims. Synthetic step changes match the stump
family. Next test whether acquiring higher quality observations
changes the gap between direct structure generation and classical
selection, holding observation logs fixed across consumers.

Independent replay verified 288 calibration fits, 13824 acquisition
paths and language products, and 1769472 predictions.
