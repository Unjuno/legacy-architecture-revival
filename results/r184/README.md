# R184 · Exact pruning reduced warm construction time by 30.8%

**PASS** for the [registered H02 construction test](../../research/R184.md) (8f6b571). Both arms matched [R183 W](../r183/README.md) on the complete ordered shortlist digest, all subsequent questions and answers, winning rank and exported table in all 384 tasks. Therefore both retain 376 targets, recover 365 languages exactly and average 99.54% accuracy over length-68 inputs. This is accuracy preservation against exhaustive search. It does not establish a faster deployed executor or H2/H3.

|Block|P / W mean warm time [paired 95%]|P faster /128|Median P / W ms|
|---|---|---:|---:|
|18401|0.721 [0.693,0.754]|125|33.00 / 47.33|
|18402|0.672 [0.645,0.701]|126|33.22 / 48.61|
|18403|0.686 [0.656,0.716]|122|38.59 / 55.19|

Upper bounds were below 0.80 in every block, using 10000 paired task bootstrap draws per block. These intervals condition on one session, one timing per arm per task and a warm catalogue. No hardware or clock variability across sessions is estimated.

|Mean measurement|W exhaustive|P branch and bound|
|---|---:|---:|
|Topologies visited|160675|106618|
|Topologies reaching mask scoring|160675|4973|
|Minimal languages scored|3705306|116659|
|Ranking and conversion to selector input, ms|37.95|21.09|
|Active selection, ms|16.18|16.34|
|Warm build through 11-byte packing, ms|54.15|37.45|
|384 builds plus setup, s|24.46|18.09|

Only 3.15% of candidate languages needed scoring on average. Bounds still require visiting many topologies, and the 16 active calls take almost as much time as the pruned search. P needs the entire catalogue plus 4325376 bytes reserved for the group index. Measured common setup was 3.671 s, additional index preparation 35.49 ms. At the mean saving of 16.70 ms per task, three tasks cover index preparation if both arms already pay for the catalogue. This estimate excludes rebuilds and memory cost. The setup-inclusive totals add shared setup once to each arm's measured warm sum. Combined peak RSS was 271696 KiB. No isolated peak, energy or lifecycle measurement.

## Why the bound preserves order

Each of 6427 groups contains 25 complete transition tables sharing their first eight entries. For a query word, the index stores a terminal state if every completion agrees and a sentinel otherwise. At each known endpoint, a single acceptance bit must serve all observations reaching it. If three labels are positive and two negative, at least two errors are unavoidable. Summing minority counts over disjoint endpoints gives a lower bound measured in mismatched observations, irrespective of minimality. Ignoring unresolved queries cannot increase it. The topology check repeats the argument with all endpoints known.

The scan visits transition tuples and then masks in lexical order. Once 1024 items are available, any later candidate tying the worst retained loss loses the tie break. A lower bound at least that high safely skips a group or topology. Before the list fills, pruning is disabled. This argument depends on tie order. A learned traversal would need to track the full ranking key or prune only strict inequalities.

## Reproduction and audit

Synthetic reuse of R183 seeds 18301–3. The same 40 noisy observations enter each route, followed by 16 active calls with shared flips. W and P run in the same process in task-key randomized order. Timing includes array preparation, C++ ranking, selector conversion, simulated replies and packing. It excludes prior data acquisition, digesting, validation, logging and deployment. No model training or inference. Intel Xeon Platinum 8573C, uncontrolled clock, one thread, batch one, GCC 14.2 with POPCNT, integer tables and 64-bit observation masks, CPython 3.12.14, NumPy 2.3.5, scikit-learn 1.8.0 for repository imports.

runs.jsonl stores arm order, timings in ns, ordered pool digest, transcript and model. The five counters are groups tested, groups skipped, topologies visited, topologies scored and minimal masks scored. audit.json has block timing ranges in ns and aggregate means in ms. The first analysis run transposed the paired timing matrix incorrectly and stopped before estimating intervals. The corrected checker used the same raw data. The separate edge test matched independent full rescoring for five tied, contradictory or varied traces in both modes and rejected three malformed inputs. R183 independently verified all reference rankings.

```sh
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
g++ -O3 -Wall -Wextra -mpopcnt -shared -fPIC "$d/r184.cpp" -o "$p/lib.so"
python "$d/r184.py" "$p/run" "$p/lib.so"
python scripts/check_r184.py "$p/run" > "$p/run/audit.json"
python scripts/r184_edges.py "$p/lib.so"
```

Next test a compact index of per-state query masks to lower the cost of checking bounds. Charge its construction and storage, and retain exact ordered equality as a gate.
