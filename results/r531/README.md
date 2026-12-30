# R531 · How much can one more comparison reveal?

**PASS for the limitation.** Even giving the selector the entire
candidate group before it asks, mean optimal winner accuracy is
94.387% (95% Hoeffding interval 90.922–97.853%). This excludes
99% under the specified prior on this panel. It does not establish
a gap to a teacher restricted to the same information.

[Plan](../../research/R531.md) 4ed34d79 · [code](../../scripts/r531.py)
c09f5385 · [counts and groups](runs.jsonl) · [summary and host](report.json)

|Information and decision|Mean correct %|
|---|---:|
|No question, posterior plurality|80.023|
|R509 MLP question, balance builder|85.467|
|Same question, posterior plurality|85.856|
|One question chosen to maximize the three sampled groups together|91.294|
|Best question per group, posterior plurality|94.387|

The learned rows average three archived fits. The fourth row is
optimistic for choosing a reusable question since selection sees
the evaluation groups. The last row relaxes the original interface.
An unrestricted decoder can specialize its answer to each group.
These are offline diagnostics. The comparison suggests investigating
which question to ask before investing in a more complex rule decoder.
The decoder change alone recovers only 0.389 percentage points here.

## Why this is an information bound

Condition on signs and 14 directed pairs. R509 fresh() samples a
uniform permutation then uniform pair positions. Every compatible
order has equal likelihood. Signature rejection depends on observed
edges, so this conditional symmetry survives selection. For each
graph let L be the positive integer count of compatible orders.
For one group and question, count orders by Boolean answer and
winning byte (0–255). In each branch a decision can be right for
at most the largest such count. Choosing that byte attains the
bound. Add both maxima, divide by L and maximize over all 14
missing pairs. Repeating an observed pair gives no information.
Randomization cannot improve this maximum. Recovering the entire
order instead has optimal probability 1/L without a reply and
min(2,L)/L with one, since two distinct orders disagree on a pair.
Panel means are 1.575% and 3.149%. Exact order and winner recovery
are different objectives.

Every probability is dimensionless. Integrate out hidden orders
exactly, then average three independent uniform groups of 64 distinct
bytes on each of 512 fixed graphs. For 1536 bounded independent
group scores the two-sided radius is sqrt(log(40)/(2 × 1536)).
No population claim across graphs or nonuniform priors. Further
answers, richer specifications or external information change the
problem. This does not identify a historical cause of failure.

## Replay

    python -S scripts/r531.py /tmp/new531
    OPENBLAS_NUM_THREADS=1 python scripts/check_r531.py

CPython standard library, single pinned thread, integer counts
and binary64 means. Panel analysis took 2.97 s including raw writes.
No runtime speed claim. Graph IDs index R509 lines from zero.
Each optimal vector follows lexicographic missing pairs. Balance
counts follow fit order. The independent NumPy 2.3.5 audit starts
from all 40320 permutations, computes signed scores by matrix
multiplication and recovers implied edges by unanimous precedence.
All 1536 groups, branch-aggregated counts and the primary decision
matched. Next vary reply budget on fresh groups with the same
information available to the learned and classical selectors.
