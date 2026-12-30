# A structural limit on transferring the two-round probe policy

[R743 protocol](../../research/R743.md) · [transfer results](report.json) · [R744](../../research/R744.md) · [R745](../../research/R745.md) · [R746](../../research/R746.md)

Replace the 15 unordered marker pairs with all 35 unordered triples over five types, including repetitions. Each probe is a multiset of exactly five markers. A rule fires if three distinct positions realize the hidden multiset. The executor enumerates matching triples of marker IDs. This synthetic extension tests acquisition under a changed grammar. It makes no claim about the historical FAUSTUS rule set.

## R743 | Transfer without refitting

Freeze [R737](../r737/README.md) proposal counts. Keep the first four R728 probes, activation-count and posterior-decile features, and R739 noise grid. Rebuild only the classical likelihood table and widen the terminal tie masks. Only one of 2016 prefix/probe feature lookups per fit used a bin unseen during training. All 35 three-marker witnesses distinguish exactly their own key. One archived pair search stream reproduced its policies at all budgets.

|Proposals per prefix|Uniform|Balance|Frozen learned|
|---|---:|---:|---:|
|1|19.06%|22.69%|23.05%|
|16|25.25%|26.95%|27.08%|
|236|27.50%|28.66%|28.37%|

Mean exact recovery across five streams and all grid cells. At 16 candidates the learned advantage averaged 0.125 percentage points (range −0.58 to +0.99). Only two fits met the half-point threshold, **UNCERTAIN**. Median full build times at 16 were 22.17, 22.55 and 21.47 ms respectively, excluding the archived training cost. The setup enumerates triple events explicitly. These times are specific to that implementation. With clean labels the same 16-candidate policies recovered 76.00%, 81.14% and 76.57% respectively. Optimizing noisy recovery need not maximize noiseless identifiability.

## R744–746 | What no learner can repair under these constraints

**With the inherited first batch, at most 31 of 35 keys can be correctly decoded under a uniform prior without noise.** The [R744 certificate](../r744/report.json) includes a matching witness. The four initial bits partition keys into 11 classes. The all-negative class contains 13 keys. Its 126 possible next probes induce just 49 distinct nonconstant binary partitions after complement elimination. All 211876 four-partition choices were enumerated. The maximum is nine terminal classes here. The other first-answer classes can be fully separated. One key per distinct transcript is optimal under the uniform prior. Smaller sets of probes cannot improve this maximum because adding a probe only refines classes.

**Even changing the first four probes cannot give perfect identification.** The [R745 search](../r745/report.json) stopped without a witness after 300 selected starts, so it was inconclusive. [R746](../r746/report.json) then enumerated all first-batch possibilities up to symmetry. For noiseless existence, order within each batch does not matter, and duplicate probes can be replaced by additional distinct probes while ignoring their answers. Every size-four subset can be built by adding one probe to a size-three subset. Keeping one representative per marker-permutation orbit at each depth is complete because the added probe can be permuted along with the subset. Summed orbit sizes exactly matched the binomial counts at every level.

All 10,009,125 first subsets reduce to 89,937 representatives. For every representative the all-negative branch alone defeats full identification. The first solver recursively splits classes using nonconstant probe partitions, pruning a class larger than the remaining binary answer capacity. The [second verifier](../r746/verification.json) shares the orbit enumeration but recomputes probe membership by choosing positions. It represents every pair of still-confusable keys as a requirement and searches for four probes covering all requirements. At each step any solution must contain a probe separating the chosen unresolved pair. If more than 16 keys remain, four bits cannot suffice.

The cover verifier checked all 89,937 representatives and 57,833 distinct residual sets. An initial slow run was stopped to add a necessary bound. With n residual keys and d answers left, each key can have at most 2^d − 1 unresolved partners in a feasible solution. Twice the unresolved pair count cannot exceed n times that limit. The optimized verifier completed from scratch.

This rules out a perfect two-round 4+4 design for this specific probe alphabet even with unlimited offline computation. The 31-key optimum applies only to the inherited first stage. No global optimum below 35 was established. The result does not rule out different batch sizes, more feedback rounds, larger probes or other observations. Next hold eight labels fixed and let each of the last four depend on earlier answers.

## Replay

R743 generation b96dfbea, R744 4a552857, R745 f7db4b38, R746 780566b5. AMD EPYC 9V74 CPU 2, uncontrolled clock, single thread, CPython 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0 imported through prior modules. Integer likelihoods and exact rational expectations, binary64 proposal sampling. R743 seeds 74351–5 with frozen 73701–5 fits. Three rotated builds per budget. Miss and alarm independently range over 4,14,24,34,44 percent. R745 seed 74501. Exact enumerations have no sampling intervals. Initial R743 startup imported the prior from the wrong module. The first pair regression compared Python tuples to archived lists. Both were corrected before reporting results.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
for n in 743 744 745 746; do
  mkdir "$D/$n"
  taskset -c 2 python "scripts/r$n.py" "$D/$n"
done
python scripts/check_r743.py "$D/743"
python scripts/check_r746.py "$D/746"
python scripts/check_r743.py results/r743
python scripts/check_r746.py results/r746
```
