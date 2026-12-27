# R227 · Eight discriminating observations recovered 119 more languages

[Protocol a441adf](../../research/R227.md) · [paired summary](summary.json) · [individual records](runs.jsonl). Controlled synthetic replay of R226. No new test population.

|Seed|Stop /128|Random /128|Active /128|Active minus random pp [95%]|Warm V/B [95%]|
|---|---:|---:|---:|---:|---:|
|22601|57|76|112|28.13 [20.31,35.94]|0.747 [0.702,0.796]|
|22602|51|64|104|31.25 [23.44,39.06]|0.739 [0.697,0.781]|
|22603|55|68|111|33.59 [25.78,42.19]|0.786 [0.740,0.834]|

**H06 PASS** for this replay. Freeze 1,024 candidates after 40 noisy answers. Among words separating the current first two candidates, A chooses the first that most evenly splits the top 16. R draws uniformly with replacement. Both rerank after each answer. Relative to stopping, A gained 164 and lost zero. R gained 47 and lost two. Switching R to A gained 119, lost zero and left 265 unchanged. Of 57 remaining active failures, nine targets were already absent and 48 were present. Correct predictions over 38,400 held-out length-68 words rose from 34,160 at stop to 35,697 random and 37,693 active.

The eight simulated calls and selection averaged 14.24 ms active and 13.61 ms random, including 13.34 and 13.47 ms respectively for a common NumPy vote matrix. This deliberately equalizes preparation. Random selection could compute just eight columns. The existing lazy native selector reproduced every active trace. Prefer it for the next deployment test. Real answer latency and monetary costs remain unknown.

**H02 PASS** at 10% warm savings under interleaving. B is R222 and V combines both R225 optimizations. Each measurement includes simulated acquisition of 40 observations, ranking, validation, serialization and 100 byte-table queries. The eight-call extension above is timed separately. Five shuffled pairs per task, one warmup pair per block. All ordered digests matched. The shared index took 1.118 s to build. This result coexists with the [R226 failure](../r226/README.md). Repetitions, aggregation, scheduling and cache conditions changed together. Neither test isolates a machine-independent advantage. No decision on H1–3 or teacher parity.

## Reproduction

Single thread, batch one, uncontrolled clock, GCC 14.2.0 AVX2 integer scan, NumPy integer votes. [Environment](meta.json) includes combined peak. Summary task times are min, median and max of task medians in ns, changes are gains, losses and unchanged. Independent checks verified all noisy labels, 384 active sequences via R186, both winners on each task via direct transitions, and byte-identical reanalysis.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
d=experiments/faustus_minimal/dfa_reconstruction
p=$(mktemp -d)
g++ -std=c++17 -O3 -mavx2 -mpopcnt -shared -fPIC "$d/r225.cpp" -o "$p/search.so"
g++ -std=c++17 -O3 -shared -fPIC "$d/r186.cpp" -o "$p/active.so"
python "$d/r227.py" "$p/run" "$p/search.so"
python scripts/test_r227.py "$p/search.so" "$p/active.so" "$p/run"
python scripts/r227_analysis.py "$p/run"
```
