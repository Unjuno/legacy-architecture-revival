# R434 · A third representative improves quality but loses reuse

[Protocol](../../research/R434.md) 8a27fe4 · Collection fddb59e
· [Host](meta.json) · [Raw timings](runs.jsonl) · [Results](summary.json)
· [Decimal checks](decimal.json)

**Local quality PASS, construction speed FAIL.** Use exact DP for
one-off continuous specifications here. Reducing the number of
possible late rates improved approximation quality over two bins,
but left every early-rate and price pair untouched. Projected
specifications were unique in every block. All four methods still
solved one DP per request. There was no cache hit to amortize it.

## Independent continuous draws

The executor has 80 observations and switches rates after 64.
A solves the exact scheduling problem. Q uses exact DP through
3% early rate and otherwise substitutes 9% late rate through 17%
late, 26% above. W extends exact routing through 4% early. K adds
a 2% representative to Q for late rates through 4%. All keep
the original round price. Costs use the actual probabilities.

|Distribution|N|Q above 1%|W above 1%|K above 1%|Worst K excess|
|---|---:|---:|---:|---:|---:|
|Broad|60000|16|1|0|0.5072%|
|Stress|15000|1487|169|0|0.6698%|

K resolved every observed Q violation with no new violations.
One-sided exact 95% upper bounds for the K violation probability
are 0.004993% broad and 0.019970% stress. Neither is a uniform
guarantee. The strata have different sampling laws. PCG64 seeds
43401–3 each draw 20000 broad then 5000 stress triples. Independent
uniform early and late percentages range from 1 to 35 and round
charge from 0.1 to 3 probe equivalents. Stress ranges are 3 to 5,
1 to 5 and 2 to 3 respectively. Upper endpoints excluded.

## Construction time in ms per 20000 broad specifications

|Seed|A|K|K savings|
|---|---:|---:|---:|
|43401|301.05|292.91|2.70%|
|43402|293.21|292.87|0.12%|
|43403|296.74|291.50|1.76%|

All blocks missed 20%. Medians of five shuffled passes, scalar
projection, generation and schedule validation into preallocated
buffers. No downstream execution, I/O, data generation, energy
or peak RAM measurement. Single Xeon 8573C core 0, uncontrolled
2300 MHz snapshot, GCC 14.2 -O3 -mavx2, double arithmetic.
Timing variation across three blocks cannot establish a small
advantage. Next test whether quantizing early rate and price too
can restore reuse while preserving the tail under the same
continuous sampling laws with new seeds. No H1/H2/H3 decision.

## Reproduction

Run `bash scripts/replay_r434.sh /tmp/new-r434` then
`python scripts/check_r434.py /tmp/new-r434` with R433 dependencies
and SciPy 1.17.0. Raw rows are seed, block size, pass, arm and ns.
Each NPZ holds original percentages and price index (ten times
charge), independent Bellman optimum and four 158-byte schedules
per input. All 1500000 timed outputs matched their untimed versions.
Python checked projected keys, exact schedule costs to 1e-9 absolute
tolerance, and evaluated all approximate schedules under original
rates. The post hoc 45-digit Decimal audit checked the worst and
closest-to-threshold row per approximate arm and block (27 distinct
arm-row checks) to 1e-12. R433 Decimal results reproduced unchanged.
