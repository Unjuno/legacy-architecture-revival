# R202 · Does a structural prior survive reversal?

[Registration](../../research/R202.md) ad0bd68. Freeze the [R201](../r201/README.md) minimum-loss tie set and change only tie selection. Each of 768 new synthetic five-state tasks has 48 responses with independent 5% flips. Target topologies exclude historical training and evaluation data as in R201 plus R201 itself.

## How to interpret the populations

We constructed an artificial frequency bias using two binary attributes of a canonical table, odd self-loop count and odd number of accepting states. The four cells in binary order have matched multipliers 1, 3, 3 and 9. For reversed evaluation use 9, 3, 3 and 1. Base uses unit weights. In each condition weight each task by its gold cell only in the evaluator, normalize by total weight and average its expected exact recovery. This estimates sensitivity to a specified change in prevalence. These are correlated reweightings of one sample, not three new cohorts or observations about natural data.

Historical availability is simulated separately on 3456 training structures. Retain each with matched multiplier divided by nine. Of 870, 879, 847 and 860 examples respectively, 96, 273, 253 and 860 were retained. L estimates each retention probability with add-one smoothing. Only these four scores enter selection. Learning uses the base counts as well as the biased sample. The synthetic retention rule is known by construction, so K, which uses that rule directly, is an important cost control.

D keeps the first tied candidate. R selects uniformly. L uses the learned matched prior in all conditions. K always uses the known matched prior. P knows the current distribution and selects by its multiplier. O uses the true identity to diagnose candidate availability. All but D and O use uniform probabilities among equal best scores. Each possible selection is a single 11-byte DFA. Expected accuracy averages over tie choices, without sampling new outputs. P and O are diagnostics.

## Reproduce on Linux x86 with POPCNT

```sh
set -e
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -std=c++17 -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r185.cpp" "$d/r186.cpp" -o "$p/search.so"
cc -DR199 -Wall -Wextra -O3 -shared -fPIC "$d/r188.c" "$d/dfa5.c" -o "$p/bench.so"
cc -DR199 -Wall -Wextra -O3 -DMEASURE "$d/r188.c" "$d/dfa5.c" -o "$p/peak"
python "$d/r188.py" "$p/run" "$p/search.so" --r202
python "$d/r188_deploy.py" "$p/run" "$p/bench.so" "$p/peak"
python "$d/r202.py" "$p/run"
python scripts/check_r188.py "$p/run"
python scripts/r202_analysis.py "$p/run"
```

Xeon Platinum 8573C, uncontrolled clocks, GCC 14.2, Python 3.12.14, NumPy 2.3.5. Single CPU thread except three-worker replay. Four float64 prior values. Native controls preserve R200's five rotations of 16 calls per 64-word batch, uint8 tables and int64 voting. No runtime timing for L. Construction peak 285788 KiB excludes separate estimation. No H1/H2/H3 inference.

## H06 UNCERTAIN

|Population|Effective n|D %|R %|L %|K %|P %|O %|L minus R pp|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|Matched|488.4|82.24|81.95|83.20|83.21|83.21|88.58|+1.248|
|Base|768|82.42|82.17|82.29|82.31|82.17|88.02|+0.119|
|Reversed|495.5|83.13|82.85|82.04|82.05|83.44|87.96|−0.815|

Only 108 tasks had ties and just 47 contributed nonzero L minus R differences. Under matched weights positive contributions totaled 1.689 pp and negative ones −0.441 pp. Reversal reduced positive contributions to 0.406 pp and increased negative ones to −1.221 pp. The sign reversed in each block. These descriptive stress tests do not establish harm under arbitrary shifts. K matched L to within 0.02 pp in all three conditions. When the rule is supplied there is no observed accuracy incentive to estimate it. Knowing that conditions reversed would change the ranking, as illustrated by P.

|Seed|Matched L minus R pp [95%]|Effective n|Reversed L minus R pp [95%]|
|---|---|---:|---|
|20201|1.516 [−0.410, 3.934]|161.3|−1.653 [−3.285, −0.357]|
|20202|0.683 [−0.364, 2.160]|165.5|−0.441 [−1.391, 0.382]|
|20203|1.589 [0.247, 3.457]|161.9|−0.320 [−1.343, 0.562]|

Paired task bootstrap with 10000 draws per block. Effective n is squared sum of nonnegative weights divided by sum of their squares. None of the matched lower bounds clears one point. The pooled matched gain over stable D was only 0.965 pp. The preregistered comparator is R. Training variation is outside these intervals.

Acquisition took 8.266 s and bank construction 0.925 s across tasks. The control pipeline also spent 0.600 s on probe imitation unused by L. Shared setup was 3.121 s and synthetic preparation 0.185 s. Estimating ratios including loading historical labels took 160.5 ms once. Computing selected index sets took 6.16 ms total from loaded logs. These timings exclude original historical data creation, serialization, sampling a final tie and independent audits. No equal-time claim.

Replaying the selector with only acquired.jsonl in the evaluation folder matched all non-timing choices. Independent checks reconstructed the shortlist, vote bank, training counts, rational score ordering and exact product equivalence for each tied table. Next test an independently sampled biased population with a small separate calibration set for prior drift. Compare frozen and recalibrated ratios to uniform selection at equal information, including the cost of obtaining calibration labels.
