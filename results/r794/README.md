# R794–797 | Where collision output savings survive

**Choose the output contract first.** For projected marker events, direct emission remained faster than streaming. For ordered labeled proposals, sharing immutable marker entries helped only when consumers could accept them. On the existing Boolean relation query, changing the record alone did not help. A query-specific traversal improved on a general proposal engine but did not beat an equally specialized classical traversal.

## R794 · Projected sets

Replayed [R793](../r791/README.md) statistics exactly. Added optional [ordered iterators and records](../../experiments/faustus_minimal/collision_stream.py) without changing the existing executor. All R794 arms used one R595 labeled demonstration, R594 early propagation, and the same R787 projected output set. Both stream formats additionally matched stock ordered proposals including paths before projection. All 512 update batches matched, with 117292 projected events across tapes.

Method | Mean ms per tape | Copies ms | Dense ms | Mean traced peak bytes
---|---:|---:|---:|---:
Dictionaries retained through tape |15.032|3.497|26.567|3688786
Dictionaries released per batch |14.591|3.570|25.612|1965361
Dictionary stream |12.377|3.514|21.239|1837154
Positional tuple stream |11.091|3.432|18.750|1836999
Direct projection |9.490|3.351|15.628|1631645

**PASS** for 15% savings vs dictionary stream. Ratio 0.767 [0.741, 0.792]. The stronger tuple stream reduced the observed advantage to 14.4%, ratio 0.856 [0.823, 0.890]. Releasing dictionaries per batch cut peak allocations 46.7% vs tape retention, with only 2.9% lower mean time. Streaming also changes iteration and canonicalization. The tuple stream uses a comprehension and the dictionary stream uses set insertion, so their difference cannot be assigned entirely to record layout. Dense tapes drove most of the direct output gain. [Raw](runs.jsonl) · [summary](summary.json). An initial secondary analysis passed only two names to the five-arm order validator and stopped. Corrected the comparator ordering while retaining all five arms. No timings were replaced.

## R795 · Full ordered records

Each nested record holds (concept, left entry, right entry, label) where each entry holds marker ID, shape and path. The existing immutable tuples are borrowed, so callers must keep them immutable. Returned records may prolong input lifetimes. All 229162 ordered proposals across 512 new batches matched the stock dictionaries after expansion. Conversion for verification was outside timing except for the explicit conversion arm.

Method | Mean ms | Mean traced peak bytes | Time ratio vs original [95% interval]
---|---:|---:|---:
Original dictionaries |12.049|2958153|1
Shared entries |10.066|1516117|0.835 [0.808, 0.863]
Flat positional records |10.597|1757404|0.880 [0.842, 0.921]
Shared then converted to dictionaries |12.535|2983192|1.040 [0.990, 1.096]

**PASS** for the 10% saving with a nested consumer. There is no demonstrated benefit after conversion. Use the existing dictionary executor when the caller requires dictionaries. Tuple construction uses a helper for flat fields and an inline expression for nested records. These are implementation comparisons. [Raw](../r795/runs.jsonl) · [summary](../r795/summary.json).

## R796 · Existing downstream task

The [v2 relation task](../../experiments/faustus_minimal/relation_task_v2.py) asks whether the target has a Double Elaboration candidate. The stock path materializes all suggestions. R796 compares compiled dictionaries and nested records with identical propagation. The separate query compiler takes the acquired self-pair label, finds its accepting states in the supplied FAUSTUS transitions, discards states that cannot reach them and stops on two matching marker origins. This is symbolic specialization using supplied transitions, not learned grammar recovery.

**FAIL** for 10% savings from nested records. Mean time per 270 queries was 2.240 ms vs 2.234 ms, ratio 1.003 [0.962, 1.047]. Descriptive means for stock, existing regex BFS and compiled query were 6.994, 1.256 and 0.965 ms. All five arms matched every Boolean answer. Clean data had 1440 true positives and 2880 true negatives. On degraded graphs only 32 of 1440 positives were recovered and three negatives became positives. The target is the clean label. Faster traversal does not repair the input. Replicas on clean paths repeat graph structures. [Raw](../r796/runs.jsonl) · [summary](../r796/summary.json).

## R797 · Matched termination and transitions

The existing [regex BFS](../../experiments/faustus_minimal/bfs_baseline_v2.py) gathers all endpoints and counts work. The supplied regex transitions and accepting state were **exactly equal** to the compiled query plan. R797 runs those same transitions through the same early-return traversal. Fresh path lengths and cyclic graphs produced 4096 matching decisions, with independent clean path labels. Cyclic tests establish parity only.

Method | Mean ms per 128 queries | Mean setup µs
---|---:|---:
General stock |9.742|1.11
Existing instrumented regex BFS |1.625|1.32
Matched supplied traversal |0.922|1.78
Compiled from demonstration |0.945|43.58
Hand-unrolled traversal |0.785|0.49

**FAIL** for 5% savings over matched supplied traversal, ratio 1.025 [0.975, 1.079]. This does not establish a slowdown. The unrolled specialist was fastest here, but requires a known pattern. The compiler is useful for obtaining a query plan from a label when the equivalent traversal is unavailable. Its net development and maintenance cost remains unmeasured. [Raw](../r797/runs.jsonl) · [summary](../r797/summary.json).

## Reproduction and limits

Protocols research/R794.md through R797.md. CPython 3.12.14, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0 via existing imports. AMD EPYC 9V74, uncontrolled clock, CPU 2, integer execution, single process. Study n uses seeds 100n+1 through 100n+16. Five shuffled repetitions with cyclic collection disabled inside timing. Means of block medians and paired 95% percentile intervals over 10000 seed resamples with RNG seed n. One separate tracemalloc run per tape and arm for R794–795, excluding fixture and reference creation. Traced bytes are not process RAM. Times cover one build and the full graph-to-requested-output path after fixture creation. R794–795 retain accepted records via R594 in every condition. R796–797 report setup and execution ns separately. No neural teacher, energy measurement, or general H2/H3 claim.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
python scripts/test_r794.py
for n in 794 795 796 797; do
  mkdir "$D/r$n"
  taskset -c 2 python scripts/r$n.py "$D/r$n"
  python scripts/check_r$n.py "$D/r$n"
done
```

Next compare multiple queried labels per graph. Does sharing one general propagation pass regain an advantage over repeatedly running a specialized traversal? Vary the number of queries with equal Boolean outputs and include plan construction.
