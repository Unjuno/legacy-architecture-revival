# R536 · Spend the third comparison when a group arrives

**UNCERTAIN for 99%.** [Plan](../../research/R536.md) 53e0279e ·
[code](../../scripts/r536.py) b2f49e82 · [raw](runs.jsonl) ·
[report and host](report.json)

|Prefix|Two only %|Shared third %|Live third %|Live asks per 16|Distinct asks per 16|
|---|---:|---:|---:|---:|---:|
|Closest gap|86.693|89.796|98.116|6.357|3.221|
|Exact split|86.623|89.838|98.221|6.522|3.310|
|Frozen MLP mean|90.232|94.040|98.539|4.398|2.296|

The constructive MLP interval is 98.173–98.905%. The optimistic
two-question prefix chosen after seeing all 16 groups reached
99.630% (99.304–99.956%). These are simultaneous R534-style
bounds for two different scores. Neither establishes feasibility
for an optimized blind prefix. R537 tests one such construction.

Use R535 trees but replace balance decoding in **all** columns
with exact plurality over compatible orders. At every prefix leaf,
for each group maximize the sum of the two answer-conditioned
pluralities. Ask only on a strict improvement. A shared third
question costs one additional reply per block. The last column
counts distinct live pairs per leaf, weighting leaves by posterior
mass, with two prefix replies charged separately. Example: the
MLP uses an expected 4.296 comparisons including prefix with
exact repeat caching, versus 3 for the fixed tree. A stable
order is required. Answers from other requests do not change
the selected question. No learned model is called by this live
optimizer, which enumerates the posterior. Costs in queries do
not include enumeration, communication or fitting.

4096 blocks, R534 generator with run 536 and width 16. Each leaf
stores order count, two-only, shared and live hit totals, then
16 zero-based missing-pair IDs in lexicographic order (-1 skip).
Divide totals by 16 times compatible order count per graph after
summing leaves. Report policy arrays follow table columns in
fractions and counts. Times cover offline simulation only. Single
pinned CPU, Python integer bitsets, NumPy integer ranks and binary64
summaries. Direct permutation histogram audit checked the first
eight full blocks, all aggregate scores and inequalities.

    OPENBLAS_NUM_THREADS=1 python scripts/r536.py /tmp/new536
    OPENBLAS_NUM_THREADS=1 python scripts/check_r536.py results/r536
