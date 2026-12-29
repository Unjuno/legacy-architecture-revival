# R567–568 · Larger order spaces and learned split lists

[Reuse protocol](../../research/R567.md) and [split protocol](../../research/R568.md).
The previous six-bit problem had 90 orders. Four disjoint ordered
pairs of fields now admit 2,520 interleavings. Eight distinct
eight-bit words compete under positive lexicographic preference.
Generate the winning word for every possible order by intersecting
pair masks. A tree is either that integer word or a list containing
a cross-chain pair index followed by true and false branches.
Pairs are in lexicographic order. Only pair answers are needed
after construction. No model calls, no attention.

## R567 · UNCERTAIN

The training library expands 128 groups by chain permutations.
Each sorted key records the exact masks of possible orders for
each surviving winner. Their union recovers the state, so entropy
and deterministic ID ties are invariant to winner relabeling.
Clipping those masks at each child permits partial matches.
Test groups exclude every permutation of training groups.

|Method|Stored trees|Prep beyond shared masks, s|Mean online μs|Amortized μs|
|---|---:|---:|---:|---:|
|Whole|2496|2.512|1008|1321|
|Partial|24668|2.882|861|1210|
|Fresh|0|<0.001|1019|1080|

Whole hits occurred on 68 of 512 tasks. Partial also hit below
root on 321 tasks. Every emitted tree matched fresh construction
exactly, averaging 2.718 comparisons. The 5% time margin for
partial over whole was 44 μs (95% interval −41 to 130).
At 10,000 builds fresh was cheapest by point estimate. The
2.882 s extra prep divided by roughly 158 μs saved online
suggests about 18,300 builds for partial to repay fresh under
this session's mix. This extrapolation is sensitive to timing
tails. No statistical win over fresh is claimed.

## R568 · FAIL

[Results](../r568/report.json). Acquire the teacher's categorical
split frequencies over 128 training tasks × 24 permutations,
weighted by reachable world count. Compile the descending order
with pair ID ties. This generates a static list. Direct use
takes the first informative pair. Assisted use scores the first
eight informative pairs with entropy. All methods recursively
construct complete trees. The direct condition generates the
ordering only, not a one-shot tree. Identical input masks and
independent test groups across arms. Each learned arm pays for
its own acquisition (1.47 s assisted and 1.43 s direct).
The fast exhaustive control derives right counts by subtraction,
so use only within-run timings for comparisons.

|Order and cap|Mean questions|Mean internal nodes|Amortized μs|
|---|---:|---:|---:|
|Exhaustive entropy|2.770|9.77|587|
|Learned 8|3.734|23.93|818|
|ID 8|4.261|32.08|832|
|Shuffled 8|5.006|44.60|1173|
|Learned 1|6.092|223.33|1645|
|ID 1|6.836|404.14|2702|
|Shuffled 1|8.381|573.37|5105|

Mean nodes count internal lists in each saved tree. Relative to
exhaustive, assisted added 0.963 questions (97.5% interval
0.856 to 1.070). Its 5% time margin was −260 μs (−335 to −184).
The learned list helps within the same cap descriptively. A
global order ignores current rival differences. Fewer evaluated
pairs per node coincided with larger trees, erasing the savings
even before training costs (617 vs 534 μs online). Next test
whether an input-dependent restriction can discard provably
redundant comparisons without increasing tree size.

## Verification and reproduction

R566 replay passed before collection. All 1,536 and 3,584
trees respectively were regenerated and checked for nonempty
branches, exact leaf predictions and summed query counts via
dense positional scores over all 2,520 worlds. The independent
score check also covers all 65,536 pair masks. Raw calls are
summed over worlds. Timing uses 90 distinct local answer
sequences per group sampled by the runner (90 decisions).
Each task is a paired unit, four streams of 128 in one session.
One pinned CPU, randomized method order, batch one group.
Cost is measured synthesis plus 90 local executions plus shared
setup and arm preparation divided by 10,000. No external delays.
Timing arrays are min, median, max and mean ns. Intervals
condition on fixed training and offline measurements. Simulated
answers, no peak RAM, energy or teacher speed claim. Dense pair
masks scale exponentially. The field count and training budget
both changed since R566, precluding a causal scaling estimate.

Python 3.12.14, NumPy 2.3.5 and SciPy 1.17.0. Each meta.json
records CPU, clock snapshot, revision and preparation times.
Use new output directories. CPU times vary.

```sh
export OPENBLAS_NUM_THREADS=1
python scripts/r567.py /tmp/new567
python scripts/check_r567.py /tmp/new567
python scripts/r568.py /tmp/new568
python scripts/r568.py /tmp/new568 check
```
