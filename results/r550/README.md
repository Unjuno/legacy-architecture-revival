# R550 · More fields do not by themselves justify learned proposals

**UNCERTAIN versus DP, FAIL versus chain interleaving.**
[Plan](../../research/R550.md) a54ec1b7 · [driver](../../scripts/r550.py)
1ba64df8 · [raw](runs.jsonl) · [report](report.json) · [host](meta.json)

Cells give winner accuracy (%) and median construction time (ms)
per task. Each task has 32 requests, 64 candidates per request,
one optional comparison each, and no learned calls after building.

|Fields / chains|Guided MLP|Subset DP|Random available|Chain shuffle|
|---|---:|---:|---:|---:|
|8 / 2|93.82 / 0.640|93.33 / 0.482|91.09 / 0.451|92.77 / 0.244|
|8 / 4|67.26 / 0.709|71.22 / 0.668|67.19 / 0.465|69.75 / 0.254|
|8 / 8|50.39 / 0.675|51.22 / 0.979|50.73 / 0.439|51.22 / 0.245|
|16 / 2|79.66 / 1.854|77.54 / 1.474|72.71 / 1.416|77.44 / 0.482|
|16 / 4|39.84 / 2.211|45.17 / 3.887|42.36 / 1.595|44.92 / 0.513|
|16 / 8|18.75 / 2.108|23.78 / 27.598|21.17 / 1.445|23.19 / 0.558|
|24 / 2|76.03 / 3.966|75.51 / 3.626|73.63 / 3.022|77.37 / 0.974|
|24 / 4|34.52 / 3.849|41.06 / 13.632|40.04 / 2.824|40.70 / 0.916|
|24 / 8|17.07 / 4.257|20.39 / 375.600|18.65 / 3.240|20.53 / 0.983|

At 24 fields and eight chains, the paired DP/guided time ratio
was 79.45 (73.48–90.37). Guided accuracy minus DP was −3.32 pp
(−5.97 to −0.67), crossing the −1 pp margin. The shuffle/guided
time ratio was 0.273 (0.224–0.329), accuracy gap −3.47 pp
(−6.05 to −0.88). Shuffle was cheaper to build. It also had the
higher mean accuracy. No method approached 99%. R551 asks how
much is attributable to the single comparison.

## Why structure matters

With w independent chains of m fields each, a feasible prefix
is determined for counting purposes by w consumed lengths, each
between zero and m. The memoized subset counter visits exactly
(m+1)^w states. At 24 fields this gives 169, 2401 and 65536
states for w = 2, 4 and 8. Uniformly shuffle m copies of every
chain ID and consume the next field in that chain. Each valid
order has exactly (m!)^w preimages among (mw)! permutations.
This bypasses counting under the disjoint-chain assumption.
Additional cross-chain edges would invalidate this sampler.
All methods receive only adjacent edges and field signs.

R549 uses up to 28 proposals and keeps at most seven. Here the
moment coordinates span all incomparable pairs. For two signed
vectors of length p with dot product z, the dot product of their
pair-product coordinates is (z²−p)/2 by expanding the square.
Adding z gives the full Gram entry. All terms are dimensionless
integers. The audit directly materialized quadratic features for
36 pools and verified identical selections. It independently
checked 147456 decisions, DP counts and emitted orders. The
winner program uses first plurality ties and at most one question.

## Replay

    OPENBLAS_NUM_THREADS=1 python scripts/r550.py /tmp/new550
    OPENBLAS_NUM_THREADS=1 python scripts/check_r550.py results/r550

Requires R548 archived weights and R540 dependencies. Frozen
float64 regressors trained on eight fields, with size normalization
specified in the plan. Per-case seeds regenerate observations.
Picks are one-based indices into lexicographic cross-chain pairs
(zero skips), pos and truth are zero-based candidate positions.
Build and service times are ns, one pinned CPU, clock uncontrolled.
Service uses NumPy integer arrays over a batch of 32 requests and
includes computing vote tables. Simulated answer bits precomputed.
No deployment speed comparison. Summaries show min/median/max
times and paired ratio ranks 50/79 (98.99% nominal coverage).
Task means are the units for 98.75% t intervals. Each cell covers
permutations of one shape. No independent family or real-data claim.
