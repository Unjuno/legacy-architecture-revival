# R462 · Payback as regional traffic changes

[Registration](../../research/R462.md) 11fe504 · [Collection](meta.json)
2b0dc2d · [Analysis](summary.json) 90708a0 · [Log](runs.jsonl)
· [Independent audit](../../scripts/check_r462.py) cb1e81b

**Local H09 FAIL at 1%, PASS at 5.8825% and 15% on both metrics.**
At a fixed lifetime of 160000 requests, payback depends on how often
the specialist is used. The approximate R461 mix replicated on new
fits and queries, but seven groups lost on observed work there.

Full modeled savings per lifetime in ms, A minus U, with simultaneous
intervals. Positive favors U. The final row tests the endpoint change.

|Regional share|Expected|Wins|Observed work|Wins|
|---|---:|---:|---:|---:|
|1%|−7.29 [−10.49, −4.72]|0/24|−7.40 [−10.43, −4.36]|1/24|
|5.8825%|5.69 [2.76, 8.29]|21/24|5.81 [0.94, 10.86]|17/24|
|15%|28.26 [22.87, 33.34]|24/24|29.56 [21.97, 36.56]|24/24|
|15% minus 1%|35.55 [29.75, 40.75]|24/24|36.96 [28.81, 44.29]|24/24|

Both endpoint increases PASS. At the assumed 40 µs unit price,
mean observed work saved 2.22, 13.68 and 36.12 ms respectively
before extra processing. Median full savings were −0.00575%,
0.00350% and 0.01623%. At low exposure keep rounded leaves.
At 15% selection consistently paid back here, but the absolute
gain is small. No exact crossover is inferred. Next isolate
regional count from overall traffic by holding regional requests
fixed and varying only unrelated high-rate traffic.

All 24 refits, 6144 labels, regional expected contrasts and 432
deployment runs passed audit. The three mixes share slots and
should not be counted as independent evaluation sets.

## Reproduction and interpretation

Run `bash scripts/replay_r462.sh /tmp/new-r462` with R460
dependencies. For archived analysis copy the directory without
summary.json and run `python scripts/report_r462.py DIR`. Pinned
Xeon 8573C core 0, uncontrolled 2300 MHz snapshot, GCC 14.2
C++17 -O3 -mavx2 -ffp-contract=off, Python 3.12.14, NumPy 2.3.5
and scikit-learn 1.8.0. Double rates, byte schedules, scalar requests
in transport blocks of 250, temporary files outside service timing.

Each new R455 B draw (PCG64 46201–24) trains one 256-example
regional CART with state 45550. A emits rounded actions. U uses the
R459 selector to choose the rounded schedule or a teacher schedule
per leaf. Both use the same compressed R443 grid for early rates
above 3% with the R444 bypass logic. Evaluation seed is training
seed plus 50. For each of 160000 slots draw independent early
rates within [1,3] and (3,35], one late rate and one price.
A random rank chooses the first 1600, 9412 or 24000 slots for
regional service. Keep all other variates including tape innovations
fixed. Changing early probability also changes the tape outcome.
Exact counts remove binomial count variation present in R461.

R458 log with regional count inserted after repeat. Timing fields
after arm are common grid, sampling and labels, fit and text packing,
reference and fused selection, conversion, tree bytes, R444 service
fields and output digest. Times in ns. Each mix pays the same
measured creation costs once per alternative, including selection
only for U. Each service run includes one restore, execution and
release. Excludes audit, test generation, deployment launch and
transport. No measured external wait, energy or peak RAM result.

Per-fit NPZ includes training z,y and traces for both arms.
Expected scores for A cover all positions. U scores contain only
regional rows in input order. The other rows share A's scores
after checking policy equality. Recreate inputs via mix462.py.
Verify all 56 archived selector cases and fresh reference U texts,
repeat digests, native routing, trace replay and stopping evidence.
The independent check refits A, regenerates exact DP labels and
uses R431 to rescore every regional policy on the largest mix,
then verifies the nested subsets in both smaller mixes.

The model adds 40000 ns per probe equivalent to measured processing.
Observed equivalents are probes plus rounds times price index
divided by ten. Expected equivalents use R452 scoring. Summary
uses ns, counts and fractions. Three randomized passes per fit and
mix. Bootstrap 24 independent fit-stream units jointly, preserving
nested shares, PCG64 46299, 20000 replicates. Use medians of paired
time contrasts per unit. Two-sided 99.375% percentile intervals
target family 95% over eight tests. No interpolation or global
inference speed claim.
