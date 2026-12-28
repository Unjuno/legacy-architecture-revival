# R450 · Independent low-rate specialist comparison

[Protocol](../../research/R450.md) 0a8f0b3 · [Collection](versions.json)
d9bb71e · [Summary](summary.json) a0f0719 · [Raw timings](runs.jsonl)
**Local H09 PASS on expected and realized work, storage PASS.**
S beat both controls in all 15 paired timings per comparison at
the fixed 40 µs assumption. All 960000 decisions were certified.
S used 307682–308786 bytes vs T 321448–321816 and P 267754.
Median service times per 320000 requests were 144–163 ms S,
134–141 ms T and 506–527 ms P. T still served fastest.

Full savings in ms per 320000 requests. Positive favors S.
Brackets give conditional simultaneous intervals.

|First seed|Control|Expected|Realized|
|---|---|---:|---:|
|45001|P|218.38 [214.23, 222.53]|229.57 [184.51, 274.64]|
|45001|T|168.87 [162.61, 175.12]|179.04 [61.68, 296.40]|
|45005|P|212.91 [207.54, 218.28]|189.83 [143.46, 236.20]|
|45005|T|155.28 [148.46, 162.09]|179.23 [61.85, 296.61]|
|45009|P|220.17 [214.72, 225.61]|222.95 [176.87, 269.04]|
|45009|T|168.13 [161.16, 175.10]|173.06 [54.60, 291.52]|

Median realized full savings across groups were just 0.058–0.061%
vs T and 0.064–0.0775% vs P. The specialist spends more CPU than
T to save probes and more probes than P to save CPU. R448 used
historical T training charges, so cross-study differences cannot
be attributed solely to specialization. No twofold deployment or
global teacher claim. Next test a single CART with the same regional
oversampling and matched label budget to distinguish the effect
of training allocation from the benefit of two execution paths.


## Scope and reproduction

Run `bash scripts/replay_r450.sh /tmp/new-r450` from the repository
root or `python scripts/check_r446.py results/r450 --specialist`
to audit the archive. R449 dependencies. Python 3.12.14, NumPy
2.3.5, scikit-learn 1.8.0, GCC 14.2 C++17 -O3 -mavx2. Xeon 8573C
core 0, uncontrolled 2300 MHz snapshot. Double rates and byte
policies, scalar execution with transport blocks of 250.

P uses the packed R443 grid and exact low-rate DP. S substitutes
a regional 256-example CART only at early rates <=3%. T uses
the full R419 CART everywhere. All share one threshold-two
executor. Input streams are synthetic R440 PCG64 draws 45001–12
in groups of four, paired to specialist training seeds 45021–23.
Each R419 tree is rebuilt from 2048 archived training tasks.
Frozen controls and law, new evaluation draws and specialist fits.

Logs use R449 format with lowercase p, s and t for individual
assets. S pays for both p and s. Time covers teacher subprocess,
fitting, packing, restore, execution and release. Excludes worker
launch for serving, pipes, audit and shared input generation.
No energy or peak RAM verdict. NPZ names give first input seed.
To recover S copy P and replace rows ix with Spolicy. Sx and Sy
hold training inputs and labels. Check direct quantized DP,
independent tree predictions, replay traces and stopping evidence.
No external model calls during trace execution.

Expected work uses the R431 recurrence. Realized work sums observed
probe counts plus rounds times price index divided by ten. Full
cost adds measured construction and service to this work priced
at an assumed 40000 ns per equivalent. No measured external delay.
Summary units are ns apart from fractions, counts and binary bytes.
Each contrast fixes the observed median paired processing difference
and applies the R448 Bonferroni normal interval to iid paired work
differences across requests. Family coverage target 95% across
12 contrasts. Timing and training variability lie outside those
intervals. Five timing pairs per group share requests and training.
