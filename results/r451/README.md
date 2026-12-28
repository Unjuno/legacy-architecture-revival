# R451 · Same teacher rows, different execution paths

[Registration](../../research/R451.md) 801d285 · [Collection](versions.json)
dc15e19 · [Analysis](summary.json) a20084e · [Log](runs.jsonl)
**Local H09 PASS against both single trees for both cost measures.**
Matching teacher rows did not reproduce the hybrid's lower full
cost in this implementation. Construction explains most of the
difference. S built in 197–266 ms vs M 401–431 and L 449–583 ms
(group medians). M served fastest at 114–124 ms vs S 137–158 ms.
S used 307682–308786 bytes vs M 307464 and L 753480.

Savings in ms per group, positive favors S. Work only excludes
construction and processing. Full includes both and common work.

|Seed|Tree|Expected work only|Expected full|Realized full with simultaneous interval|
|---|---|---:|---:|---:|
|45001|M|47.02|219.07|245.73 [165.62, 325.84]|
|45005|M|30.79|228.94|222.64 [140.55, 304.74]|
|45009|M|53.04|193.94|190.78 [112.62, 268.95]|
|45001|L|12.19|257.75|256.84 [197.08, 316.61]|
|45005|L|−7.61|242.91|218.50 [156.05, 280.96]|
|45009|L|12.38|246.39|229.77 [172.81, 286.72]|

S won 8/9 timing pairs vs M and 9/9 vs L on each metric.
Median realized fractional savings across groups were only
0.064–0.083% vs M and 0.074–0.087% vs L. Above the 3% threshold
S averaged 0.00234–0.00239 extra probe equivalents per request vs
M 0.00666–0.00681. In the low-rate region M had lower mean regret
in two groups. L even saved expected work overall in group 45005.
All terminal answers agreed. Next compare already-built assets
under sustained reuse and identical deployment boundaries. The
present result cannot establish a general execution advantage.


## Method and reproducibility

Run `bash scripts/replay_r451.sh /tmp/fresh-r451` or check the
archive with `python scripts/check_r451.py results/r451`.
R450 dependencies, Linux Xeon 8573C core 0, uncontrolled 2300 MHz
snapshot, GCC 14.2 -O3 -mavx2, NumPy 2.3.5, scikit-learn 1.8.0.
Double inputs and byte actions, scalar execution, transport blocks
of 250. Three shuffled passes on each R450 group of 320000 requests.
This is a mechanism audit on reused data.

All arms pay 11761 DP solves per build. S packs the 11505 grid
rows and trains a regional tree on 256 low-rate rows. M and L fit
one CART to their concatenation, in that order. Same random state
per group and minimum two examples per leaf. M has 836 leaves,
L has 2048. Both take raw continuous rates. S has a hand-specified
routing threshold and grid quantizer. The teacher information
matches, while the inductive biases and conversion backends differ.

R449 timing schema. Lowercase p and s together build S. Native grid
packing and Python tree training costs include serialization and
label generation. Tree labeling includes a process and pipe copy.
Deployment includes binary restore, validated schedule construction,
execution and release. Excludes shared task preparation, deployment
process launch, harness transport, reference checks and power.
No peak RAM or global H1–3 claim.

Grid inputs and labels are in grid.npz. Low-rate examples, S traces,
inputs, tapes and optimal values are in the corresponding R450 NPZ.
M and L policies, traces and gaps are stored here. Verify grid
labels with direct DP, specialist labels and text against R450,
tree decisions with independent double traversal and traces by
prefix replay. Summary durations in ns. Work is probes plus rounds
times price index divided by ten, using R431 expectations or observed
counts. Apply an assumed 40000 ns per equivalent. The intervals
use paired iid work differences with normal Bonferroni adjustment
over 12 contrasts at family 95%, conditional on median paired
processing differences. Training and timing uncertainty excluded.
