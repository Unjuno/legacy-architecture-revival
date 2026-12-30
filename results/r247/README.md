# R247 | Confidence helps on average, with mixed results across panels

**H06 UNCERTAIN** under [bdf0c0d](../../research/R247.md). Replacing hard
imitation with confidence weighting gained 24 of 49,152 test words
(+0.049 pp) at cap 1024. The 0.1 pp target was missed in aggregate.
Ten tasks improved, seven worsened and 751 tied. Four exact recoveries
were gained and none lost. All four targets were already in the top 16.
Neither compiler selected any of the 34 newly reachable targets in R246.

|Student cap|Changed tables|Words fixed / broken|Hard correct|Weighted correct|Exact hard / weighted|
|---|---:|---:|---:|---:|---:|
|16|18|60 / 47|47715|47728|588 / 592|
|1024|21|64 / 40|47751|47775|587 / 591|

The wide student reached 97.198% versus 97.205% for the wide teacher.
The three-word net gap hides 165 different decisions. On task 24201044,
the R246 failure persists (60/64). An exact match to every hard vote on
the probes already minimizes confidence-weighted disagreement, so this
change alone cannot displace a zero-error choice except through a tie.

|Seed|Weighted minus hard pp [paired 95%]|
|---|---:|
|24201|−0.043 [−0.146,0.067]|
|24202|+0.122 [−0.006,0.323]|
|24203|+0.067 [−0.024,0.208]|

## Objective and verification

For each probe let Y and N be nonnegative integer weights voting yes and
no. A candidate predicting yes incurs N disagreement units, otherwise Y.
This equals min(Y,N) plus the absolute vote margin on disagreement with
the hard label. Summing over 256 probes and dividing by 256 times total
weight gives expected disagreement under the truncated teacher distribution.
No calibration against the true task distribution is assumed. The cost
array stores hard numerator, weighted numerator and common denominator.
For 638 strict majorities both choices are provably first and costs are null.

Run `bash scripts/replay_r247.sh /tmp/new-r247` from the repository root.
Same observations, candidate ordering and probes as [R246](../r246/README.md).
Hard choices matched for both caps. A scalar C++ implementation compared
all candidate pairs by bit counts on all 130 disputed tasks. Every cost
matched the margin calculation. Exact, tie and overflow fixtures passed.
Analysis replay matched byte for byte. Three previously inspected synthetic
blocks, 10,000 paired task draws per block. Single CPU thread, uncontrolled
clock, g++ -O3 AVX2 and POPCNT, int64 margins and arbitrary precision sums
checked against unsigned 128-bit sums. meta.json covers collection including
verification. Shared work prevents per-policy cost attribution.

Keep the hard baseline for now. Next test whether a compact exact teacher
execution can eliminate the apparent benefit of compiling the wide vote.
Charge the teacher only for candidates it needs to certify a prediction.
Use a matched single-table path and report build cost separately. No
deployment speed, peak comparison or H1–3 decision in this cycle.
