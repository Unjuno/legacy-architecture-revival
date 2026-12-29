# R613–614 | Concentrated parent edits favor a different removal algorithm

[R612 baseline](../r612/README.md) · [WordNet resource and notice](../r602/README.md) · [R613 protocol](../../research/R613.md) · [R614 protocol](../../research/R614.md)

WordNet 3.0 noun graph, artificial deletions and synthetic requests. Uniform samples children with at least one parent. Hub samples children with a link to one of the ten parents with the most children (288–664 each) and deletes one such link. Both use 512 deletions, switch to a disjoint 512, then restore the original graph. Query sequences are paired. This changes the location and content of removed edges, so a higher error count cannot be attributed solely to degree.

## R613 | Both endpoints UNCERTAIN

Mean ms per four-stream workload on the loaded graph. Maintenance includes restoring and deleting reverse links. Rebuild costs are in total time. All three routes also recreate target-specific sets at each stream boundary.

| Regime | List total | Group total | Rebuild total | List maintenance | Group maintenance |
|---|---:|---:|---:|---:|---:|
| Uniform | 732.95 | 865.56 | 859.60 | 2.32 | 8.52 |
| Hub | 797.35 | 780.30 | 925.98 | 3.49 | 2.69 |

With hub edits, list repair saved 10.72% versus rebuilding [−20.27, 41.71]. Grouping saved 29.63% of list maintenance [−18.20, 77.46]. Both paired 97.5% intervals span the corresponding 10% and 25% targets. Uniform grouping was costly. Neither phase differences nor ratios of the means explain all variation in total time.

Per hub deletion batch, individual removal inspected a mean 89,298 list positions versus 3,760 entries in the grouped scan. Uniform batches touched 462.375 parents on average with 11,900 positions versus 13,909.19 entries. These counts exclude shifts, hashing and allocation. CPython list removal and Python-level scans have different costs.

Ignoring the changes would give 22,048 wrong masks for hub cuts versus 5,974 for uniform cuts, each out of 1,114,112 disrupted positions. This is a counterfactual using the original graph with the same targets. The forward oracle checked all 4,456,448 positions including unedited and restored streams. All arms matched. Checks include 64 graph states, reverse edge multiplicity, list order for affected buckets and a duplicate-edge fixture. No natural-language quality claim.

## R614 | PASS for deletion only

A separate warm microbenchmark on 24 new paired seeds applies the first 512 deletions to fresh copies of touched lists. The router counts distinct parents. For batches touching at most 64 parents it scans each affected list once. Otherwise it removes links individually. This heuristic uses the R613 contrast. It does not see query answers. Means of nine-round medians in ms follow.

| Method | Uniform | Hub |
|---|---:|---:|
| Individual | 0.308 | 1.204 |
| Grouped | 0.983 | 0.236 |
| Router including dispatch | 0.339 | 0.256 |

On an equal mix, routing saved 60.31% [57.15, 63.48] against always removing individually and 51.14% [48.44, 53.85] against always grouping. Each regime's best fixed method was faster than routing within that regime. The gain comes from heterogeneous batches. All 1,296 resulting list maps matched independent filtering of forward edges. Fresh copies warm caches. Graph writes, copying, restoration, queries and initial indexing are outside this phase test. No full-path speed gate follows. Test intermediate concentrations and the actual mixture before deploying a threshold. For known stable regimes use the cheaper fixed operation.

## Reproduction

Use the versions in each meta.json. One pinned CPU, uncontrolled clock, Python lists, sets and integer masks. R613 randomized six fresh forked workers per seed. Graph extraction and parsing took 1,212.12 ms once outside workers. Input generation, worker launch, snapshots and serialization were excluded. Paired t intervals use eight R613 seed ratios or 24 R614 seed ratios. These are conditional on one graph and implementation.

R613 runs.jsonl.gz holds a row per seed with separate regime records in the R612 timing format and common hex answers. checks.json gives touched parent counts, individual inspections, grouped visits and stale errors per segment. R614 runs.jsonl stores nine deletion times in ns per method plus touched parent counts and routing decisions. Reports include minimum, median and maximum. R614 array order is uniform then hub. Use fresh paths to collect. Substitute results/r613 and results/r614 for the check commands to verify the archive.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
curl -fLsS https://wordnetcode.princeton.edu/3.0/WNdb-3.0.tar.gz -o /tmp/wn602.tar.gz
python scripts/r613.py results/new613 /tmp/wn602.tar.gz
python scripts/check_r613.py results/new613 /tmp/wn602.tar.gz
python scripts/r614.py results/new614 /tmp/wn602.tar.gz
python scripts/r614.py results/new614 /tmp/wn602.tar.gz check
```
