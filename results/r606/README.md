# R606–607 | Cost of revising a WordNet query

[R606 plan](../../research/R606.md) · [R607 plan](../../research/R607.md) · [resource definition and notice](../r602/README.md)

The R602 five flags use inclusive noun reachability across all senses. This changes the first four targets individually from animal, plant, artifact and person to bird, tree, vehicle and worker. Location stays fixed. This is a real graph with a synthetic request pattern. Parent edges never change. Neither sentence inference nor general ontology maintenance is measured.

## R606 | FAIL on total savings

Eight paired streams of five versions with 8,192 distinct keys per version. Forked children start with a loaded graph. Means in milliseconds include one reverse index build where applicable. Snapshot columns are median KiB at the final version except the peak which is the child high-water value.

| Route | Index | Initial | Four updates | Queries | Total | RSS | Private | Peak |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Shared walk | 0.00 | 0.13 | 0.21 | 262.94 | 263.28 | 139144 | 38436 | 139120 |
| Forward rebuild | 0.00 | 77.33 | 189.62 | 85.67 | 352.62 | 148504 | 49604 | 148336 |
| Private copy | 0.01 | 23.34 | 12.30 | 152.25 | 187.91 | 148496 | 47830 | 148336 |
| Reverse rebuild | 49.92 | 15.57 | 31.93 | 71.69 | 169.12 | 142024 | 44136 | 141936 |
| Reverse bit repair | 49.50 | 16.77 | 12.82 | 73.04 | 152.14 | 142042 | 43604 | 141936 |

Repair clears the changed bit on descendants of the old target and sets it on descendants of the replacement. Empty masks are deleted. The shared child index is built once per worker. The update phase dropped by about 60%, but paired total savings were 9.56% [2.45, 16.67], below 25%. The initial index and the actual lookups absorb most of the total. The R605 private route pays for a shallow graph copy per version and specializes it during queries. Parent database extraction and parsing took 1,334.85 ms once, outside worker timing.

Child baseline RSS was 138,976 KiB. Each worker shares the parent graph initially. Touching Python objects can dirty shared pages. Private clean plus dirty pages measure neither table payload nor total host usage. Linux smaps_rollup and getrusage use different accounting and sampling, so reported peak can fall slightly below the live snapshot. They should not be subtracted. Updating a route drops the previous callable in the timed section. Recursive Python closures may defer reclamation to cyclic garbage collection. Fork, workload sampling, instrumentation, serialization and process teardown are excluded.

## R607 | UNCERTAIN on the interaction

Two round trips produce 16 changes and 17 versions. Short workloads are prefixes of the long ones within each version. A third route replaces just one set of descendants per change, retaining the other four. It evaluates five set memberships for each sense instead of fetching one bit mask. Mean worker times in ms include index preparation.

| Queries per version | Route | Index | Initial | Updates | Queries | Total |
|---:|---|---:|---:|---:|---:|---:|
| 256 | Reverse rebuild | 59.34 | 14.12 | 136.68 | 17.03 | 227.17 |
| 256 | Bit repair | 56.16 | 15.02 | 47.49 | 15.15 | 133.81 |
| 256 | Replace set | 57.39 | 11.52 | 20.14 | 18.06 | 107.12 |
| 8,192 | Reverse rebuild | 69.51 | 13.00 | 130.01 | 146.60 | 359.12 |
| 8,192 | Bit repair | 102.36 | 16.66 | 56.51 | 164.53 | 340.06 |
| 8,192 | Replace set | 70.63 | 9.82 | 28.33 | 200.32 | 309.10 |

Paired bit repair savings were 39.88% [28.88, 50.88] for short and 4.95% [−35.41, 45.32] for long streams. Short passed the 25% subgate. The short minus long difference of 34.93 percentage points [−12.81, 82.66] crossed zero. Mean ratios differ from ratios of means. The identical index builder took markedly different times between arms. The set route had the lowest observed totals and slowest query phases. These descriptive comparisons do not establish a winning route. In particular R607 excludes the index-free shared walk, which could dominate at low volume. Compare it directly next, with repeated timings and shared setup charged separately.

## Verification and reproduction

Same machine settings as recorded per run in meta.json. Single pinned CPU, uncontrolled frequency, Python integer and collection operations, one lemma at a time. Eight workload seeds per study with overlapping vocabulary. R606 intervals are paired 95% t intervals and R607 primary intervals use 97.5%. Only the latter has nested workloads. No repeated worker for the same arm and seed. All arms within a workload had identical byte streams. Independent forward ancestor closure checked 327,680 R606 answers and 1,114,112 R607 long answers. The 34,816 short answers were verified as exact prefixes.

R606 uses runs.jsonl and R607 uses runs.jsonl.gz. Each seed includes one hex stream per version and size after checking equality. Arm records give initial index ns, per-version setup and query ns, and memory samples in KiB (RSS, private, peak) before construction, after indexing and after each version. Reports give per-arm minimum, median and maximum totals alongside phase means. The archive stays outside Git. From repository root use fresh directories for collection or use results/r606 and results/r607 in the check commands to verify existing records.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
curl -fLsS https://wordnetcode.princeton.edu/3.0/WNdb-3.0.tar.gz -o /tmp/wn602.tar.gz
python scripts/r606.py results/new606 /tmp/wn602.tar.gz
python scripts/r606.py results/new606 /tmp/wn602.tar.gz check
python scripts/r607.py results/new607 /tmp/wn602.tar.gz
python scripts/r607.py results/new607 /tmp/wn602.tar.gz check
```
