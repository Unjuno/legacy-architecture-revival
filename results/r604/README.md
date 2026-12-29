# R604–605 | Paying for WordNet flags in memory and time

[R603 baseline and data notice](../r602/README.md) · [R604 plan](../../research/R604.md) · [R605 plan](../../research/R605.md)

A real resource with synthetic requests. Each answer is a five-bit union across all noun senses of inclusive reachability to the same five R602 synsets. Exactness concerns WordNet 3.0 traversal only. No natural-language labels, semantic disambiguation, teacher inference or H1–H3 decision.

## R604 | UNCERTAIN

R603 replay, eight paired seeds, 32 fresh processes. The byte array uses the integer noun record offset divided by 32 with truncation. A linear scan rejects repeated or out-of-order slots before use. Five-bit values leave 255 for missing entries. Both arrays allocate 478,127 payload bytes. Lazy fill computed a mean 61,838.25 of 82,115 entries. Delaying computation saves no array payload. All four arms matched R603's independently verified bytes for 524,288 workload positions.

| Method | Setup ms | 1,024 ms | 8,192 ms | 32,768 ms | 65,536 ms | Median peak KiB |
|---|---:|---:|---:|---:|---:|---:|
| Shared walk | 0.05 | 8.06 | 51.45 | 185.61 | 390.28 | 164,640 |
| Eager dictionary | 53.67 | 59.89 | 69.55 | 96.75 | 132.51 | 166,816 |
| Eager array | 68.91 | 70.55 | 80.15 | 108.17 | 142.49 | 164,640 |
| Lazy array | 13.00 | 19.91 | 43.40 | 100.13 | 165.64 | 164,646 |

Times are cumulative means starting from a loaded graph. Adding extraction and parsing gives 1,436.52, 1,050.81, 1,058.06 and 1,149.45 ms respectively at the final prefix. The paired mean peak reduction against the eager dictionary was 2,142 KiB [2,081, 2,203]. Lazy versus shared peak difference was +6 KiB [−4.07, 16.07]. Mean paired time savings against shared were 52.39% [23.54, 81.23]. These intervals do not establish either no extra peak versus shared or twofold speed. Ratios are paired within workers' workload seeds, so the mean saving differs from a ratio of mean times. Secondary eager timing is descriptive. The fastest final mean was the dictionary. Array indexing requires integer conversion and validation.

## R605 | UNCERTAIN

Twelve paired workload seeds, 24 fresh workers. The disposable worker replaces a visited synset's parent tuple with its five-bit integer after resolving its parents. This assumes an acyclic graph and private ownership. It preserves the archive on disk. It loses the ability to answer arbitrary new target sets from the same in-memory graph. Do not use this route for shared mutable data or changing targets.

| Method | Setup ms | 1,024 ms | 8,192 ms | 32,768 ms | 65,536 ms | Median peak KiB |
|---|---:|---:|---:|---:|---:|---:|
| Shared walk | 0.05 | 6.14 | 45.24 | 175.70 | 351.19 | 164,866 |
| Disposable graph | 0.04 | 5.06 | 24.05 | 94.75 | 153.12 | 164,866 |

Mean paired savings were 55.46% [39.12, 71.79]. Mean incremental peak was −1.67 KiB [−8.23, 4.90]. Neither strict gate clears. Adding extraction and parsing gives 1,236.57 versus 1,007.51 ms. The 786,432 paired workload positions matched reverse graph traversal. A separate all-key test matched both arrays and the disposable route against shared traversal on 117,798 noun keys and replayed the disposable route in reverse order after specializing all 82,115 synsets. The test also covers repeated queries, multiple senses and a diamond hierarchy.

Use ordinary traversal for small or changing workloads. For stable targets with many requests, dictionary compilation remains a useful latency control. Test the compact routes under a deployment memory budget before selecting one. Next isolate allocator effects by measuring live resident bytes and peak on a preloaded snapshot, while keeping full process costs visible. No target change or real-world query frequencies measured.

## Reproduction

From repository root with the versions in each meta.json and the R602 pinned archive. The scripts validate its digest. Use new directories for collection. Check archived data by substituting r604 and r605 in the verification commands. Keep WordNet outside the repository.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
curl -fLsS https://wordnetcode.princeton.edu/3.0/WNdb-3.0.tar.gz -o /tmp/wn602.tar.gz
python scripts/r604.py results/new604 /tmp/wn602.tar.gz
python scripts/check_r604.py results/new604
python scripts/r605.py results/new605 /tmp/wn602.tar.gz
python scripts/r605.py results/new605 /tmp/wn602.tar.gz check
python scripts/check_r605.py /tmp/wn602.tar.gz
```

Single pinned CPU, Python integers, serial single-lemma execution, uncontrolled frequency. Each runs.jsonl row holds one shared hex result stream after arm equality checks. Worker fields give extraction and parser ns, cumulative ns at setup and four prefixes, process high-water KiB before and after, plus optional occupied slots and payload bytes. Output serialization and diagnostic counting occur after timing and RSS sampling. Report arrays contain minimum, median and maximum. Intervals are paired 97.5% t intervals conditional on this graph and overlapping workloads. Process peaks include Python imports, parsing and workload allocation. Equal medians cannot prove no incremental memory. No direct cross-study arm comparison is paired.
