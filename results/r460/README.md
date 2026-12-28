# R460 · Four streams per fused selection

[Registration](../../research/R460.md) 2cd579b · [Collection](meta.json)
6501c29 · [Analysis](summary.json) · [Timing log](runs.jsonl)
· [Sensitivity](sensitivity.json) 962e9d8

**All five local gates PASS at the registered setting.** With
one build per 320000 requests and an assumed 40 µs per equivalent,
the observed work reduction was worth 25.39 ms on average. U added
4.85 ms of measured processing including selection, leaving 20.54 ms
of modeled savings. Median fractional savings were only 0.00564%.
Seed 46021 lost 0.79 ms on observed full cost. A won on measured
processing alone in 21/24 groups.

|A minus U per group unless specified|Mean|99% interval|Positive groups|
|---|---:|---:|---:|
|Reference minus twice fused selection, ms|13.35|12.15 to 14.71|24/24|
|Expected equivalents|698.47|622.37 to 787.57|24/24|
|Observed equivalents|634.74|489.03 to 787.25|24/24|
|Expected full cost, ms|23.09|17.23 to 30.53|24/24|
|Observed full cost, ms|20.54|13.26 to 28.68|23/24|

Offline selection medians were 26.48 ms reference and 6.76 ms
fused. The reference also emits diagnostic T. All 7.68 million
paired decisions were certified. Audit c183bd0 regenerated all
6144 regional labels and checked dimensions and 96 stream seeds.

Mean modeled parity was 6.94 µs per equivalent in expectation and
7.64 µs on observed work. At 10 µs only 12/24 groups won on either
measure. These exploratory prices are not reliability guarantees.
R459 at 80000 requests was uncertain on different draws. To isolate
lifetime from draw variation, next time nested prefixes of identical
streams with the same trained assets and one release per prefix.

## Execution and verification

Run `bash scripts/replay_r460.sh /tmp/new-r460` with the R459
dependencies. Check archived results with
`python scripts/check_r459.py results/r460`. To recompute statistics,
copy the archive without summary.json and sensitivity.json and run
`python scripts/report_r458.py DIR --retain-four` followed by
`python scripts/sensitivity_r460.py DIR`. The shared report script
reproduced both R458 and R459 summaries byte for byte.

R459 worker with R446 retention, Linux Xeon 8573C core 0,
uncontrolled 2300 MHz snapshot, GCC 14.2 C++17 -O3 -mavx2
-ffp-contract=off, Python 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0.
Scalar requests, double rates and byte schedules. Pipe transport
in blocks of 250 outside service time. No external wait, energy
measurement, peak RAM or general teacher verdict.

R455 B regional training seeds 46001–24, 256 exact DP labels per
fit. CART state 45550. Each fit processes four consecutive R440
PCG64 streams, starting at 46051 for the first fit and advancing
by four per fit through 46146. Each A/U pair shares all inputs and
the R443 compressed grid. Only early rates <=3% use the tree.
A emits rounded mean actions. U selects between A and intact
training schedules using R431 expected work per leaf. Each trial
loads once and releases once after 320000 requests.

R458 file schema. NPZ stores training rows and labels, trace and
expected work per request, and output digests. Recreate the inputs
with scripts/streams460.py. Verify 56 archived U trees before
collection, all new U selections against R457, identical outputs
across repeats, unchanged schedules outside the region, independent
regional scores, replayed traces and prefix stopping certificates.
R459 reference also computes diagnostic T, so the speed test
compares offline workflows with different output scope.

Wall time includes shared grid creation, label generation, fitting
and packing once per alternative, then conversion, restore, schedule
construction, execution and release. U pays one fused selection
including power tables, subprocess and formatting. Exclude common
test generation, deployment launch, pipes and verification. Add
40000 ns per equivalent to model external work. Observed work sums
probes plus rounds times the third coordinate divided by ten.
Conditional expected work uses R452 scoring. External prices are
assumptions. Positive savings favor U.

Summary units are ns, equivalents, fractions and counts. Three
shuffled paired passes per independent fit-stream group, median
paired time contrasts within group. Bootstrap 24 groups jointly
20000 times (PCG64 46099), 99% percentile intervals with family
target 95% for five tests. Additional descriptive sensitivity
components are paired conversion, service and negative selection
time in ns. Mean break-even price divides the average additional
processing time by average work saved. No interval for this ratio.
