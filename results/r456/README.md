# R456 · Does a selected sampling design transfer?

[Protocol](../../research/R456.md) 631971f · [Development](dev/summary.json)
· [Confirmation](confirm/summary.json) · [Audit](audit.json)
**All four H02 contrasts UNCERTAIN.** The development winner E
did not establish an improvement over either control. Its expected
mean was slightly worse than B on confirmation. E beat B on only
14 of 32 expected means. Keep B as a fixed baseline. This does
not establish equivalence or rule out other sampling designs.

|Confirmation metric|I|B|E|
|---|---:|---:|---:|
|Expected mean|68.21800|68.20646|68.20755|
|Expected SD across fits|0.01995|0.01049|0.01330|
|Observed mean|68.20573|68.19732|68.19705|
|Observed SD across fits|0.02065|0.01252|0.01491|

|Control minus E|Mean saving|Paired interval|E wins|
|---|---:|---:|---:|
|Expected I|0.010445|[−0.000154, 0.021326]|21/32|
|Expected B|−0.001094|[−0.008117, 0.005853]|14/32|
|Observed I|0.008681|[−0.001956, 0.019315]|20/32|
|Observed B|0.000267|[−0.008078, 0.008473]|15/32|

The audit reproduced 43008 labels and found no exact overlap.
Screening alone took 0.940 s across the three logged phases.
No demonstrated gain justifies charging a new search per task.
Next test whether the CART loss is limiting transfer by comparing
rounded mean leaves with valid teacher schedules selected by
expected work on training examples, holding splits and labels fixed.

## Development selection

The screening stage used 12 paired draws per design and chose the
lowest mean expected work among C, D, E and L. E was written to the
development summary before the independent confirmation process
started. The two controls were retained regardless of rank.

|Design|Bins for early rate, late rate and price|Expected mean|
|---|---|---:|
|I|iid|68.23942|
|B|8 × 4 × 8|68.23016|
|C|16 × 2 × 8|68.22733|
|D|8 × 2 × 16|68.22128|
|E|4 × 8 × 8|68.21859|
|L|Latin hypercube, 256 strata per axis|68.23163|

## Replay and scope

Run `bash scripts/replay_r456.sh /tmp/new-r456` from root with
R455 dependencies. Collection b2ae22a, audit c71ea0a. Pinned
Xeon 8573C core 0, uncontrolled 2300 MHz snapshot, GCC 14.2
-O3 -mavx2 C++17, Python 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0.
Double rates, byte actions, scalar requests and 250-row transport.
See [development host](dev/meta.json) and [confirmation host](confirm/meta.json).

Each directory follows the R455 archive schema. PCG64 seed 45600
for development queries, 45601–12 for training. Confirmation uses
45650 and 45651–82 respectively. Each phase shares 80000 synthetic
low-rate queries and tapes across fits. Within each training pair
use common jitter and row permutation. L independently permutes
the 256 strata on each axis. Check occupancy, shared jitter,
tree digests, regenerated tapes, every stopping certificate and
independent trace replay. Cross-check R452 expected scores every
100th query. The final audit regenerates all DP labels and checks
for exact feature overlaps between phases and train/test splits.

CART state 45550, minimum two examples per leaf, 256 exact DP
labels per fit. Selection adds 72 fits and 18432 labels. The
audit lists partial offline wall times for coordinate transforms,
labeling and fitting. Excludes shared randomness, packing and
evaluation. Fixed arm order. No runtime speed or global H1–3 claim.
Work is probe equivalents per request, with probes plus rounds
times price index divided by ten on observed tapes. Intervals
resample 32 paired training draws 20000 times, conditional on the
selected design, shared confirmation queries and fixed CART state.
Four percentile intervals at 98.75% target family 95%. No inference
about shifts in input law, full deployment or repeated selection.
