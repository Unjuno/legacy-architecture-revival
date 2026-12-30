# R560–561 · Which restrictions cost questions?

[Restriction protocol](../../research/R560.md) and [tree protocol](../../research/R561.md).
Synthetic six-field diagnostic following R559. Each task supplies
eight ordered distinct integers in [0,63] as bit strings. Positive
bits are preferred. Choose the lexicographic maximum under an
unknown interleaving of three ordered pairs. All 90 orders are
equally likely. Only truthful cross-chain comparison answers
are available at execution. One task is the sampling unit.

## R560 · A restriction independent of training loss

Every monotone count table orders the three heads by ID, then the
three tails by ID at the root. Even retraining with perfect cost
labels cannot change this first conflict action within that class.
There can still be different actions on different candidate sets.

|Policy|Mean questions over 512 tasks|
|---|---:|
|Repeat first conflict|1.63748|
|First conflict then optimal|1.58032|
|Best linear extension for first conflict then optimal|1.49794|
|Unrestricted optimal pair tree|1.49169|

**PASS**. Optimizing only the initial extension saved 0.08238
questions [0.06389, 0.10087] at 95%, improving 122 tasks.
Further relaxing the first action saved only 0.00625 on average.
This demonstrates a limitation of fixed ties and count ordering
jointly. It does not establish that learning richer features pays.

The DP stores the minimum summed path length over a nonempty set
of possible orders. Unanimous winners cost zero. Otherwise every
informative pair partitions the set into two smaller children.
Charge one question per order plus both children's optimal costs
and take the minimum. Induction on set size establishes optimality.
Divide by 90 for expected root questions. In runs.jsonl, q indexes
lexicographic cross-chain pairs, costs charges each possible root
with optimal continuation, allowed lists reachable first moves.
Empty costs indicate unanimity. Independent set recursion and
R555 replay (eight repetitions of candidates, constant padding)
verified all tasks.

## R561 · Partial learning and complete executable output

[Summary](../r561/report.json) and [training costs](../r561/meta.json).
The learned component scores splits using aggregate candidate
statistics. A fixed recursive builder generates the entire tree
one node at a time. There is no separate one-shot generator.
A node stores pair index, true child, false child. An integer
leaf stores the winning candidate value. Training uses exact DP
regret on greedy trajectories only. The entropy baseline minimizes
the sum of child winner entropies weighted by child sizes.
Both enumerate the same worlds, score each informative pair once
per node and stop on unanimity. The executor reads only a tree
and comparison replies simulated with bit masks.

On 512 fresh tasks, repeated first took 1.71241 questions, learned
1.61797, entropy 1.59688 and exact DP 1.56172. **FAIL** for
learned savings vs entropy, −0.02109 [−0.03316, −0.00903].
Across the three fits, fewer/equal/more questions than entropy
occurred on 53/380/79, 56/376/80 and 53/377/82 tasks.
All 2,048 trees passed independent branch reachability, type,
depth cost and winner checks over 184,320 executions. No repair
or runtime model calls. No claim of transfer to larger domains.

Generating 13,127 training rows took 4.54 s and fitting one forest
0.89–1.03 s. Mean construction including winner enumeration took
1.369 ms for entropy and 10.589 ms averaged across fits. Mean
execution per 90 worlds took 35.86 vs 44.90 μs. At those means
there is no payback even ignoring training. Timings include Python
dispatch and simulated replies. Shared world indices and cached
partitions, independent audit, file IO, maintenance, energy and
peak memory are outside the cost comparison. Branch caches are
warm after training. No deployment speed or teacher conclusion.

Next test whether identical aggregate split features have
incompatible optimal costs. This separates feature ambiguity
from forest approximation and off-policy error. Exact enumeration
itself is a scaling bottleneck.

## Reproduction

One pinned CPU, batch one task, Python integer masks and sklearn
1.8.0 defaults except parameters in r561.py, SciPy 1.17.0.
See meta.json in each run for revisions and environment. Intervals
use paired task means conditional on frozen fits. R561 report
arrays give minimum, median, maximum and mean. The first field
in that report denotes repeated first. R561 uses archived R560
candidate groups. Use fresh paths.

```sh
export OPENBLAS_NUM_THREADS=1
python scripts/r560.py /tmp/run560
python scripts/check_r560.py /tmp/run560
python scripts/r561.py /tmp/run561
python scripts/check_r561.py /tmp/run561
```
