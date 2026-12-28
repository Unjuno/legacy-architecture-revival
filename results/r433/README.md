# R433 · Both integer-grid guards fail between grid points

[Registration](../../research/R433.md) eddfa71 · Collection 9f79b2c
· [Environment](meta.json) · [Census](audit.npz) · [Summary](summary.json)
· [Decimal verification](decimal.json)

**Local quality gate FAIL for both S and W.** The R432 result
replicated on all 35700 original rows. Half steps add 241128 new
specifications. The maximum allowed relative expected operating
excess is 1% per specification. Means alone conceal these failures.

|Rule|New violations|Mean excess|Maximum|Distinct DP inputs across both grids|
|---|---:|---:|---:|---:|
|Q original two bins|66|0.00714%|1.56465%|27612|
|S exact corner|54|0.00670%|1.56465%|27907|
|W exact through 4%|9|0.00499%|1.11307%|35400|
|I interval diagnostic|9|0.00594%|1.11307%|28202|

All variants use exact DP through 3% early probability. S also
uses it at exactly 4% early and <=3% late. Of S's failures, 45
occur at 3.5% and nine at 4.5%. The worst has 3.5% early, 1% late
and round charge 2.9 probe equivalents. Extending the corner to
the interval above 3% through 4% (I) removes the first group,
matching W's failure count with fewer distinct solver inputs.
Both miss the 4.5% group, worst at 1% late and charge 2.8.
An equality check explains only part of the failure. The two-bin
approximation also incurs material error beyond the widened cutoff.
I and Q are descriptive. Distinct inputs do not measure runtime.

Keep R432's recommendation confined to its grid. Next test whether
a third representative for low late rates controls regret without
adding more early-rate exceptions, using independent continuous draws.
This census establishes neither a continuous bound nor an H1/H2/H3
result.

## Reproduction

Run `bash scripts/replay_r433.sh /tmp/new-r433` and then
`python scripts/check_r433.py /tmp/new-r433`. R432 Python dependencies,
NumPy 2.3.5, GCC 14.2 -O3 -mavx2, Xeon 8573C core 0, uncontrolled
2300 MHz snapshot. Scalar double DP, Python evaluation in chunks
of 4096. Collection took 13.26 s including archive creation. No
online timing, RAM or energy comparison.

Each audit row stores half (twice early percentage, late percentage
and price index), block (0 original or diagnostic seed 43301–3),
policy (158 exact batch lengths), optimum (independent Bellman
minimum), exact (evaluated policy), keys (zero-based representative
row) and approx (representative cost at original rates). Round
charge is price index divided by ten. See [code](../../scripts/r433.py)
for masks. Rates run from 1% through 35%, unequal, and price indices
from 1 through 30, all by halves. Partitions describe one exhaustive
synthetic grid. They supply no independent sampling interval.

Original schedules matched R420 bytewise. Maximum absolute discrepancy
between the evaluated exact policy and independent closed-form
minimum was below 4.3e-14 probe equivalents. A post hoc 45-digit
Decimal recurrence checked all new Q violations and the 20 nearest
threshold rows (79 distinct). All threshold decisions agreed.
