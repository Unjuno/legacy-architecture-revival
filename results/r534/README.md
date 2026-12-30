# R534 · Three replies can suffice with group access

**UNCERTAIN for joint separation.** [Plan](../../research/R534.md)
1293fc3f · [driver](../../scripts/r534.py) 438f620e · [blocks](runs.jsonl)
· [summary and host](report.json) · [independent check](../../scripts/check_r534.py)

|Question access|Three-reply mean %|Simultaneous bounds %|
|---|---:|---:|
|Each group independently optimized|99.907|99.596–100|
|One tree optimized after seeing four groups|99.063|98.669–99.456|

The first lower bound exceeds 99%. This is exact optimization
over candidate-aware policies under the R531 prior. It requires
the group before questions and potentially expensive computation.
The second interval crosses 99%. The four-group optimum is an
upper bound in expectation for policies that acquire once before
any groups are known. Its lower bound cannot prove feasibility
for such policies. R535 tightens this relaxation on new draws.

|Blind reusable acquisition|Two replies %|Three replies %|Median three-level tree build µs|
|---|---:|---:|---:|
|Closest balance|86.460|89.832|551|
|Exact split|86.445|89.767|891|
|MLP, three fits averaged|90.171|94.016|1117–1171|

The third reply improved the MLP result by 3.845 pp. With the
same three replies it beat closest balance by 4.184 pp. These
are descriptive paired comparisons. All use R502 balance decoding.
The MLP sees observations and size only. No model is used after
acquisition. Reusing the resulting eight-field rule does not buy
new knowledge. Neither an empirical teacher nor online speed was
tested. Timing is for building every feasible branch once per
sampled graph in fixed method order, including intermediate rules.
Binary32 MLP, Python graph routines, single pinned CPU, batch one
tree. See report for min, median, max in ns and whole-run seconds.
No model loading in tree timings, no interaction delays, no new
training. Timing differences include implementation overhead.

## Exact search and archive conventions for R534–535

Represent the compatible orders by a bit set. A question partitions
it into two subsets. At zero remaining depth, count the plurality
of winner votes per group. Store each count and their sum. At
positive depth, maximize the sum of two child values independently
for each coordinate over all nonconstant questions. The final
coordinate requires one common split. The other coordinates allow
individual splits. Stopping is always available. A perfect shared
score implies perfection on each group, allowing early return.
Every leaf may return a different byte per group even in the shared
case. All counts are integers. The optimizer has no hidden-order
label at decision time, only its exact posterior.

Each graph row contains blocks in draw order. For each block,
bounds contains per-group optimal hit counts followed by shared
total hits. Divide totals by group count times n compatible orders.
Scores store total hits at two and three replies by policy. The
first two levels of each emitted tree matched R532. Apply R533
empirical Bernstein bounds on independent block accuracies with
the registered tail allocation. Clip limits to [0,1]. This targets
uniform sampling from the existing synthetic panel only.

    OPENBLAS_NUM_THREADS=1 python scripts/r534.py /tmp/new534
    OPENBLAS_NUM_THREADS=1 python scripts/check_r534.py results/r534

R532 dependencies. Eight independent direct partition checks
passed using exhaustive permutation filtering and recursion with
no memoization. All 4096 inequalities and aggregate means checked.

    OPENBLAS_NUM_THREADS=1 python scripts/replay_r534.py 534

Every emitted rule matched independent reconstruction via unanimous
precedence over all remaining permutations. Both control depths
replayed for all groups and policies.
