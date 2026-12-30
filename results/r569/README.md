# R569–570 · Skip entropy work without changing the tree

[Task and costs](../r567/README.md), [screen protocol](../../research/R569.md),
[replication protocol](../../research/R570.md) and [replication data](../r570/report.json).
R568 discarded potentially useful questions. Here the exhaustive
tree is the contract. Each new run has four fresh streams of
128 groups and excludes previous candidate sets up to chain
permutation. Each group has eight words and 2,520 possible worlds.

## Why the shortcut works

With exactly two possible winners, their world masks partition
the current state. If the true side of a question equals either
mask, both children are pure. Weighted conditional entropy is
nonnegative, so the first such question attains its minimum of
zero and respects the original tie rule. With no separating
question the implementation still checks every informative pair.
The binary arithmetic variant counts the first winner on the
true side and obtains the other three cell counts by subtraction.
It uses the same log table and adds two terms without sorting.
At larger nodes all arms call the R568 full scorer.

## R569 · UNCERTAIN

Of 4,921 internal nodes, 2,970 had two winners and 1,834 had
a perfect separation. Screening avoided 24,738 of 84,835
entropy evaluations (29.16%). It still incurs mask probes.
All four policies emitted the same trees and averaged 2.722
questions. Mean amortized μs were 583.0 exhaustive, 485.6
screen alone, 457.3 binary alone and 490.5 combined.
The paired 5% margin for combined against exhaustive was
63.3 μs [−27.4, 154.1] at 95%. One 22.51 ms combined build
remains in the record. No exclusion or change of estimator.

## R570 · UNCERTAIN

On new tasks independently of the R569 observations, randomize
four arms in each of five rounds. Each timing includes tree
construction and 90 simulated decisions. Add setup and policy
preparation spread over 10,000 builds. Typical time averages
within-task medians. The raw mean retains all five rounds.

|Policy|Typical μs|Raw mean μs|
|---|---:|---:|
|Exhaustive|552.84|612.30|
|Screen alone|463.32|534.24|
|Binary alone|436.65|502.99|
|Combined|415.71|485.40|

The incremental saving over binary alone was 4.80% on typical
time. The 5% margin was −0.89 μs [−12.25, 10.46]. The 24.8%
typical reduction relative to exhaustive is descriptive. This
run has a different primary comparator and estimator from R569.
No evidence here for a twofold speedup against a modern teacher.
The dense world table remains the main scaling constraint. Next
test a representation of reachable orders that avoids building
a table for every word pair, charging initialization and peak RAM.

## Reproduction and checks

R568 replay passed for 3,584 trees before collection. In each
new run the R567 audit reconstructed all 2,048 trees and checked
every leaf against dense lexicographic winners for all worlds.
R570 also asserts all repeated outputs during collection.
Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, pinned CPU, batch
one group. Each meta.json captures revision and hardware snapshot.
Integer world masks, floating entropy. Paired task t intervals
condition on a single setup timing and CPU session. No external
service delay, power or RAM measurement. R570 rounds store pairs
of build and execution ns. Online quantiles are minimum, median,
95th percentile and maximum. R569 uses R567 timing conventions.

```sh
export OPENBLAS_NUM_THREADS=1
python scripts/r569.py /tmp/new569
python scripts/r569.py /tmp/new569 check
python scripts/r570.py /tmp/new570
python scripts/r570.py /tmp/new570 check
```
