# R608 | Does a reverse index pay for changing WordNet queries?

[Protocol](../../research/R608.md) · [R607 workload](../r606/README.md) · [resource and notice](../r602/README.md) · [measurements](report.json)

Use the R602 all-sense, inclusive five-bit reachability task. The graph is real. The distribution of requests and revisions is synthetic. No language or sense-disambiguation ground truth is implied. This replaces the R607 comparison's missing index-free control.

* Shared walks the parent graph once per lemma with a fresh visited set.
* Memo stores each encountered synset's five-bit result until the next target change. It has no reverse index.
* Sets builds a reverse index and retains one descendant set per target. Each revision replaces only changed sets.
* Patch builds the same reverse index, clears the old bit on descendants of the outgoing target and sets it for the incoming target.

Each seed supplies 17 segments of 4,096 distinct keys. Short segments use the first 256. Online processes two round trips through the R607 target sequence with 16 changes. Offline grouping retains the same requests including duplicates, stably combining all occurrences of a target tuple. It makes four changes. This requires advance knowledge of requests. Grouping and restoring external order are excluded from time. Lookup locality and cache reuse also change. This comparison cannot identify a pure update effect.

One pinned CPU, Python integers, one lemma at a time, uncontrolled frequency. Each seed randomizes size/schedule order and then arm order. Each arm runs three consecutive times with fresh application state in one isolated fork. The rounds themselves are consecutive within the randomized worker order. The preloaded parent paid 1,418.36 ms for extraction and parsing once. Times include index construction per round, initial target setup, updates and output bytes. They exclude worker launch, input preparation, diagnostics, final teardown and serialization. Setup dominates if the graph must be loaded for a single short workload.

## Reproduction

Use a fresh path for collection or results/r608 for archived checking. The pinned archive stays outside Git.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
curl -fLsS https://wordnetcode.princeton.edu/3.0/WNdb-3.0.tar.gz -o /tmp/wn602.tar.gz
python scripts/r608.py results/new608 /tmp/wn602.tar.gz
python scripts/check_r608.py results/new608 /tmp/wn602.tar.gz
```

See meta.json for versions and clock snapshot. In runs.jsonl.gz each row contains the seed, size, schedule, ordered hex answer batches and four arms. Each arm stores three timing vectors and before/after memory snapshots. Vectors give index, target setup plus revisions, total wall and total thread CPU in ns. Snapshots give RSS, private clean plus dirty and child peak in KiB. The report uses the same timing columns in ms with per-worker medians averaged over seeds and raw minimum, median and maximum. Confidence intervals are conditional on the fixed graph, eight paired streams and this implementation.

## R608 | PASS for the indexed versus index-free crossover

Mean wall ms per 17-segment stream, including construction. Query counts are per original segment. Total requests are 4,352 or 69,632.

| Queries | Schedule | Shared | Sets | Patch | Memo |
|---|---|---:|---:|---:|---:|
| 256 | Online | 24.06 | 101.23 | 135.43 | 21.58 |
| 256 | Grouped | 23.77 | 104.61 | 104.76 | 18.62 |
| 4,096 | Online | 381.61 | 213.56 | 225.27 | 174.71 |
| 4,096 | Grouped | 385.51 | 189.32 | 186.22 | 174.58 |

Online, shared saved 76.14% [70.47, 81.81] against sets at low volume. Sets saved 43.54% [37.22, 49.87] against shared at high volume. Both paired 97.5% intervals clear 20%. At low volume even the mean 45.38 ms sets index build exceeded the entire shared stream. At high volume the grouped patch reduced target setup and revision time from 64.51 to 28.41 ms. Memo had the lowest observed time throughout. That exploratory ranking motivated an independent workload check.

## R609 | UNCERTAIN for a 10% memo advantage at both loads

[Plan](../../research/R609.md) · [Results](../r609/report.json). Twelve new workload seeds on the same graph and target sequence. Same online worker, three rounds per arm. Two controls selected from R608 before collection. Per-stream wall ms and median final private KiB follow.

| Queries | Control | Control ms | Memo ms | Paired saving, 97.5% interval | Private KiB, control / memo |
|---|---|---:|---:|---|---:|
| 256 | Shared | 24.85 | 17.68 | 30.14% [21.57, 38.71] | 32,170 / 32,218 |
| 4,096 | Sets | 226.07 | 204.51 | 10.57% [5.75, 15.39] | 77,246 / 39,004 |

The short endpoint passed. The long interval includes smaller savings than required. Savings average paired fractions, so they differ from ratios of means. At high volume sets spent 55.11 ms building the index and 37.92 ms setting targets and applying changes. Memo spent 1.85 ms combined but more time answering the requests. If deployment already owns the reverse index, this ranking may change. Test that single boundary next. The parent paid 943.84 ms in extraction and parsing once. Child private memory includes copy-on-write pages. No isolated model-size or H2 result.

R608 and R609 each checked every arm and round for exact equality before storing one answer stream. Independent ancestor closure verified per-request flags across 1,183,744 scheduled positions in R608 and 887,808 in R609. Workload seeds overlap in vocabulary. No gain from a learned generator is implied. Reproduce R609 with the same environment and archive.

```sh
python scripts/r609.py results/new609 /tmp/wn602.tar.gz
python scripts/check_r609.py results/new609 /tmp/wn602.tar.gz
```
