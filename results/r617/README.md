# R617–618 | Stable concept bits under changing targets

[R616 baseline](../r615/README.md) · [WordNet resource and notice](../r602/README.md) · [R617 protocol](../../research/R617.md) · [R618 protocol](../../research/R618.md)

Real WordNet 3.0 graph with synthetic target schedules, requests and edge disruptions. Reuse the R616 four streams and empirical deletion threshold of 259. Each seed has four graph versions, 17 segments per version and 4,096 requests per segment. An output has five bits indicating whether any noun sense reaches each active target's first indexed noun sense. Graph mutations invalidate **all** target data at stream boundaries. Only reverse adjacency survives and is repaired. No access to future targets during policy execution.

* Sets replaces the descendant set for each changed slot. Cached keeps all encountered descendant sets in the stream and checks five memberships per sense.
* Patch clears and sets the affected descendant bits for changed slots in a five-bit dictionary.
* Packed assigns each newly encountered target a stable bit. A synset dictionary stores membership in every encountered target. OR across senses, then map that aggregate to the requested five bits using a 512-byte table per ordered tuple. Unused bits are ignored, including when an old tuple reappears after new targets arrive.
* Sparse uses the same stable codes and memoizes only encountered aggregate-to-output mappings per tuple. It computes the five tests on a cache miss. These are Python dictionaries with object overhead, not compact byte arrays.

## R617 | Nine targets

Mean ms over four loaded-graph streams. Other includes queries, output materialization, loop overhead and clearing. Peak is median worker high-water RSS in KiB. These are descriptive components of the paired totals.

| Arm | Index | Graph edits | Targets | Other | Total | Peak |
|---|---:|---:|---:|---:|---:|---:|
| Sets | 56.72 | 4.89 | 132.33 | 386.59 | 580.52 | 159276 |
| Cached | 58.26 | 5.67 | 53.23 | 391.99 | 509.16 | 159276 |
| Patch | 56.20 | 5.07 | 235.78 | 308.87 | 605.92 | 160108 |
| Packed | 63.34 | 6.29 | 67.48 | 285.62 | 422.73 | 160032 |

PASS against Sets. Packed saved 26.67% [18.25, 35.08]. UNCERTAIN against Cached at the 10% gate, saving 16.19% [6.32, 26.05]. Both intervals are paired 97.5% t intervals over 12 workload ratios. Packed won 11 of 12 seeds per comparison. Caching already eliminates much target construction. Packed spent more on target setup than Cached but reduced the remaining execution time. Peak memory increased. The loaded graph comparison excludes 1,029.41 ms of common extraction and parsing. Neither teacher parity nor sentence quality is measured.

## R618 | FAIL for sparse projection at 32 targets

Eight new seeds, each with identical queries and graph versions across both target schedules. The wide schedule steps by two positions around the frozen 32-word ring, yielding 16 distinct five-slot tuples and one repeat. The nine-target schedule repeats five tuples. Target identity, recurrence and churn all change. The difference cannot be attributed to cardinality alone.

| Targets | Arm | Target setup ms | Other ms | Total ms |
|---|---|---:|---:|---:|
| 9 | Cached | 78.81 | 562.76 | 727.12 |
| 9 | Packed | 86.51 | 424.43 | 587.96 |
| 9 | Sparse | 80.28 | 446.04 | 606.48 |
| 32 | Cached | 103.20 | 514.91 | 692.20 |
| 32 | Patch | 412.94 | 432.75 | 919.61 |
| 32 | Sparse | 122.72 | 541.33 | 746.98 |

Totals also charge initial indexing and graph edits. Sparse versus Cached saved −7.69% [−21.22, 5.83] at 32 targets. The paired 95% upper bound rules out the prespecified 10% benefit on this pilot. It does not establish a slowdown. Sparse versus Packed at nine saved −3.32% [−12.37, 5.73] descriptively. All median child peaks were 160,784 KiB. The common parent paid 1,080.69 ms for extraction and parsing. Hardware and allocator variability preclude pooling absolute times across runs.

The oracle reconstructed 737–829 distinct (tuple, aggregate) keys per wide stream and 142–171 per nine-target stream. A full 32-bit lookup would need 2³² one-byte entries per tuple. No such table was allocated. Sparse limits allocation to observed keys but pays Python dictionary access and miss costs. It has no general small-space guarantee. Keep Cached as the simple wide-schedule baseline. Next hold target count and identity fixed while varying recurrence to identify where stable bits help. No general H1–H3 inference.

## Checks and reproduction

The independent forward oracle verified 3,342,336 positions in R617 and 4,456,448 in R618. Additional fixtures cover all 512 nine-bit masks, revisiting old tuples after growth, repeated slots, the nine-target limit and reset, and fully overlapping 32-bit masks. One fork per seed, method and schedule, randomized order, one pinned CPU and Python integer operations. Clock frequency uncontrolled. Sampling, parent preparation, process launch, diagnostic snapshots and teardown excluded.

Use meta.json versions and the R612 raw format. R618 nests the records under nine and wide. Reports include total minimum, median and maximum. Each raw answer stream is stored once after equality checks. The residual includes cache disposal. Use fresh paths for collection and substitute results/r617 and results/r618 for archived checks.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
curl -fLsS https://wordnetcode.princeton.edu/3.0/WNdb-3.0.tar.gz -o /tmp/wn602.tar.gz
python scripts/r617.py results/new617 /tmp/wn602.tar.gz
python scripts/check_r617.py results/new617 /tmp/wn602.tar.gz
python scripts/r618.py results/new618 /tmp/wn602.tar.gz
python scripts/check_r618.py results/new618 /tmp/wn602.tar.gz
```
