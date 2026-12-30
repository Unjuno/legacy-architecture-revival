# R548 · Synthesize seven priorities from observations

**H08 UNCERTAIN, H09 UNCERTAIN.** [Plan](../../research/R548.md)
2064131a and clarification 31281cac · [builder](../../scripts/build_r548.py)
· [service](../../scripts/r548.py) 62196580 · [training and costs](build.json)
· [native jobs](meta.json) · [results](report.json)

|Leaf proposal|Valid slots %|Distinct per leaf|Winner %|Build median s|Service ns/task|
|---|---:|---:|---:|---:|---:|
|Random available node (Kahn)|100|5.42|95.477|0.472|2330|
|Predicted ranks, direct sort|82.80|4.90|95.822|1.064|2009|
|Predicted ranks, constrained|100|5.91|97.595|1.246|2596|
|Subset count and unrank|100|6.71|97.754|0.406|2825|
|R544 full enumeration and compression|100|6.71|98.685|1.168|2355|

The guided loss was 1.089 pp (95% paired interval 0.932–1.247).
The build speed ratios were 1.394, 0.938 and 1.075. No consistent
twofold reduction. The DP control was cheaper to construct in these
Python runs and slightly more accurate on average. Its service
latency was higher in this small sample. Timings are descriptive.
Do not count ignored invalid slots as an efficiency gain.

## What was generated

Freeze the R537 two-question tree. Each of its four leaves gives
16 directed comparisons. No hidden rank or future group is supplied
to the generator. A 6–32–7 ReLU regressor predicts seven marginal
rank quantiles per field in one forward pass over eight R502 feature
rows. Targets are sorted ranks across training extensions at the
seven midpoint positions. Shuffle the seven predictions independently
per field, then order fields in each slot by predicted priority.
Direct sorting can violate an edge. Drop invalid slots, without
resampling, and return an abstention on an empty leaf. The three
fits had 2, 2 and 1 empty leaves. The constrained decoder instead
chooses the lowest predicted rank among nodes with no outstanding
predecessors. It changes the construction algorithm. It does not
learn a new executor. Repeated orders count as multiple votes.
Marginal predictions do not guarantee joint consistency.

The DP recursively counts completions from each reachable subset
of placed fields, samples distinct integer tickets and decodes
them by subtracting successor counts. This avoids listing all
orders during generation. Kahn draws a random available field
at each step, with replacement across slots. The two controls
use no learned weights. All methods retain the same source signs
and compile the missing-pair outcomes from the emitted orders.
The existing acquisition tree itself required prior enumeration.
This experiment only eliminates enumeration at leaf generation.

## Verification and reproduction

Use the R540 Python dependencies. The fresh simulation fixture
enumerates permutations only for evaluation. Each request samples
64 distinct candidates. Every task has eight requests and one
uniform compatible hidden order, conditional on the fixed R509
graph. Shared training and test signatures were excluded at the
16-edge leaf level. The 512 training graphs and three NumPy weight
archives are included. NPZ arrays are input weights, output weights,
hidden bias and output bias. Fit 54801 reached the 200-epoch limit
without convergence. It was retained. Training data took 0.275 s
and fits took 1.15–1.77 s each, excluded from per-panel builds.
The Python builds include validation and packing. Timing excludes
shared R537 calibration, I/O and external latency.

    export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
    python scripts/build_r548.py /tmp/new548
    g++ -O3 -std=c++17 -Wall -Wextra -Werror -mavx512f -mavx512bw -mavx512vl -DR548 -DBUCKET scripts/r539.cpp -o /tmp/b548
    python scripts/r548.py /tmp/new548 /tmp/b548
    python scripts/check_r548.py /tmp/new548

All 13 tables passed structural and independent voting replay.
Each .tbl holds 512 graph records (little-endian uint16 row count,
three question bytes, then ten-byte R538 records). Per-leaf JSON
stores attempted, valid and distinct counts. Each .bin contains
question code and winner byte, except gold.bin stores true winner
bytes only. Code 255 denotes abstention and is always scored wrong.
One native job per table after warmup, four passes. Job fields
follow R539. Service column uses median per-method task time across
the three emitted tables, one for pair7. No service speed inference.
