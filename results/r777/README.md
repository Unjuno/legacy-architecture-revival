# R777–779 | When a pair index pays for itself

For repeated construction on this task mix, **retain the capacity check and use the compact two-slot index when memory matters**. With the recorded setup costs, the lowest projected cost among the measured methods was original rare search at 10 builds, one-slot intersection at 100, compact at 1000 and explicit pairs at 10000. The small difference between compact and explicit is uncertain. This measures constructing and validating panels, not running a teacher or answering deployed queries.

## R777 · Fresh families

Replayed [R776](replay/summary.json) first (indexed/one ratio 0.793, interval 0.771–0.817). Then sampled 1000 new vocabulary orbits excluding 16436 previous orbits, including rejected R774 draws. Five seeds per size, 100 tasks per block. Each task asks for four simultaneous five-marker probes to separate a known set of triple rules. The independent position-based union-of-two-columns checker found 429/500 feasible at size eight and 58/500 at ten. All five constructors agreed on all decisions and every returned decoder passed all-key replay. Compact and explicit produced identical panels.

The original R776 index stores one bit per unordered probe pair for each pair of rules. For zero-based probe a, its lexicographic row starts at a(251−a)/2, the sum of the preceding row lengths 125,124,... . The terminal offset for a=125 is 7875. For bit position k between 0 and 7874, binary search finds the last start no greater than k. The partner is a+1+k−start. This replaces 7875 tuples by 126 offsets. All positions and 595 coverage rows were checked against R776. Ordered uses the same storage but intersects in rarest-pair order instead of increasing bit position.

Method | Mean µs | Feasible µs | Impossible µs | Setup ms incl. shared | Extra retained bytes
---|---:|---:|---:|---:|---:
Rare search |123.99|52.77|191.60|16.27|0
One-slot |107.99|45.86|166.98|17.42|31720
Explicit pairs |83.86|40.78|124.76|22.49|1110044
Compact |84.86|40.85|126.65|20.69|606852
Ordered compact |88.93|43.33|132.23|20.71|606852

* **UNCERTAIN** for 20% mean savings over one-slot. Explicit ratio 0.777 [0.743,0.811]. The interval supports a reduction but crosses the required 0.80.
* **UNCERTAIN** for joint compact gate. Retained allocations fell 45.3%, meeting the 30% threshold. Time ratio 1.012 [0.976,1.05114] narrowly crosses the 1.05 ceiling.
* [Projections](summary.json) add setup once to task count times the observed mean. Against one-slot, estimated compact break-even is 142 builds at observed mix, 653 for feasible-only, 145 at equal shares and 82 for impossible-only. Explicit pairs need 211, 1000, 215 and 121 respectively. These are point estimates with no setup uncertainty propagation. At 1000 builds, compact costs an estimated 105.56 ms vs 125.42 ms for one-slot. Repeated queries to an already built table do not repay additional construction cost through this mechanism.

The retained and peak values in [setup](setup.json) use tracemalloc after building shared support. Traced peak was 1204140 bytes explicit vs 700872 compact. Process high-water RSS remained 26244 KiB before and after setup in all measurements, so it does not resolve this difference. In [fresh processes](../r778/rss_kib.json) median current RSS increases were 752 KiB explicit and 120 KiB compact. Heap reuse and page granularity affect RSS. No total deployment RAM or energy advantage inferred.

## R778–779 · Why moving the lookup earlier failed

Exploratory reuse of the same tasks. R778 replaced recursion with a loop over second probes separating the rarest unresolved pair, consulting the two-slot index immediately. [Mean times](../r778/summary.json) were 78.17 µs compact, 399.65 µs early lookup and 218.08 µs after deduplication. **FAIL** for early lookup, ratio 5.11 [4.96,5.26]. Absolute times should be compared within each run.

R779 kept deduplication and crossed capacity pruning with sorting. After two answers, each cell contains rules with identical codes. Two remaining bits distinguish at most four rules. The residual pair graph is a union of cliques, so degree at least four proves the cell cannot fit. The diagnostic counts actual index calls, not time.

Operation | Feasible calls | Impossible calls
---|---:|---:
Neither |1814|38605
Capacity |1094|3860
Gain sorting |1013|38605
Both |794|3860

**PASS** for at least 50% avoided calls on impossible tasks. Capacity alone removed 90.0%. Sorting cannot help a failed search that visits every remaining partition. On feasible tasks ordering helps find a witness sooner. [Individual counts](../r779/counts.jsonl) follow table order. This is evidence about pruning under this grammar, not a claim about all search algorithms.

## Reproduction

Protocols research/R777.md through R779.md. Python 3.12.14, NumPy 2.3.5 for analysis, Python integer masks, AMD EPYC 9V74, clock uncontrolled, CPU 2, one thread, batch one. Seeds 7771–7775 plus 10000 times size. R777 and R778 report task medians over five interleaved repetitions and paired ratio intervals from 10000 bootstrap resamples within size and seed. R779 is a deterministic census. Common setup includes R769 pair/cut creation once and median support construction, excluding imports and vocabulary sampling. Eleven timed builds per method and three fresh processes for memory. R777 runs store per-repetition search and validation ns. R778 stores their sum. R778 and R779 use the archived task lists.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
D=$(mktemp -d)
mkdir "$D"/{a,b,c}
python scripts/test_r776.py
taskset -c 2 python scripts/r777.py "$D/a"
taskset -c 2 python scripts/check_r777.py "$D/a"
taskset -c 2 python scripts/r778.py "$D/b"
python scripts/check_r778.py "$D/b"
taskset -c 2 python scripts/r779.py "$D/c"
cmp "$D/c/counts.jsonl" results/r779/counts.jsonl
```

Next test whether learned selection among constructors improves total costs on unseen workload mixes compared with the fixed compact and a deterministic horizon rule. H2 and H3 teacher comparisons remain open.
