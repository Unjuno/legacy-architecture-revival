# R843–844 | Who should choose the next missing fact?

[First design](../../research/R843.md) · [Results](summary.json) ·
[Follow-up design](../../research/R844.md) · [Fresh results](../r844/summary.json)

**R843 PASS on reads only.** Direct policy generation saved 2.74%
[2.58, 2.90] versus greedy. Of 2,560 contexts it improved 187, worsened
72 and tied 2,301. Generating just the root saved 3.62%, improving
188 and worsening 18. Exact enumeration saved 4.14%. Thus even optimal
ordering has limited room over this greedy comparator.

**R844 PASS on build time.** On fresh tasks, backward optimization
matched the independent minimum on every context and saved 51.45%
[50.49, 52.07] of mean preparation plus construction time versus root
assistance. This advantage holds before charging the generator training.
Prefer backward optimization for three erasures when reads matter.

|Method|R843 mean reads|R844 mean reads|R844 mean build µs|
|---|---:|---:|---:|
|Fixed order|1.6185|1.6680|58.20|
|Greedy|1.3205|1.3786|73.66|
|Direct|1.2843|1.3388|124.03|
|Generated root|1.2726|1.3260|131.27|
|Enumerate|1.2658|1.3187|159.43|
|Backward|Not run|1.3187|63.73|

For a single use, backward costs about 5.54 µs more than fixed order
to save 0.3493 expected reads. The build-only trade reverses at about
15.86 µs per read assuming equal traversal overhead and additive costs.
This is a projection. No source lookup latency was measured here.
R842 single-erasure SQLite timings are not substituted. For cheaper
reads, compare with eager collection that skips world construction.

## What was learned

Use the R841 mixture and degree rule, three unobserved slots, five
triple requests. Each possible completion has positive mass. Its weight
is proportional to four raised to the number of positive edges plus
four raised to the number of negatives, by summing both mixture
likelihoods. Only observed facts, the rule and the query set enter
preparation. Generate eight possible output masks and weights once.
The predictor sees first-occurrence codes for the equality partition
and visible count features. A regression tree predicts twelve expected
costs learned from simulated four-type tasks. Argmin selects one
discrete program without evaluating candidates at deployment. This is
a finite policy selector with a fixed compiler, not arbitrary synthesis.
The program specifies a first slot and a second for each first answer.
The third is forced. All arms stop when remaining worlds agree. A
compiled tree needs no model calls. Greedy minimizes unsettled mass
one step ahead. Root assistance substitutes only the first choice.

For backward optimization the first read is common unless all agree.
For each root outcome, add its probability mass if unsettled. For each
possible second choice, add the mass of each resulting pair whose two
answers differ. Keep the cheaper second choice per branch and the
cheapest root. These are exactly the probabilities of requiring reads
two and three. Independent dynamic programming over subsets checks
optimality. An independent OR evaluator checks every leaf answer and
read count in all eight worlds. Both panels use five seed clusters,
so bootstrap intervals are exploratory. No real semantic, H1–H3,
energy, RAM or larger-policy claim. Next increase missing slots and
test whether symbolic shortcuts survive exponential preparation.

## Replay

R843 runner d8767468, R844 runner 5912b850. Linux AMD EPYC 9V74,
uncontrolled clock, CPython 3.12.14, sklearn 1.8.0, NumPy 2.3.5,
one CPU, integer masks and float64 costs, sklearn tree prediction,
batch one context. Each runs.jsonl includes observed task, hidden slot
order, five requests and common preparation ns. Per arm fields are
policy, eight (hit mask, reads) pairs, compile including selection ns
and execution ns across all eight worlds. Summary ns rows are min,
median and max for preparation, construction, eight-world execution
and sum. One timing per task and arm. Counts integrate posterior mass.
Each meta.json stores seed, label generation ns, fit ns and tree size.
R843 median label generation was 333.2 ms and fitting 7.49 ms. Charge
both once per learned model or divide by served contexts. Classical
arms have neither charge. No generated policy won on both cost axes.

~~~sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for n in 843 844; do
  D=$(mktemp -d)
  taskset -c 2 python scripts/r$n.py "$D"
  python scripts/check_r$n.py "$D"
done
~~~

For audit alone copy each archived runs.jsonl to a fresh directory and
run the corresponding checker with assertions enabled.
