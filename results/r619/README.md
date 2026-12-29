# R619–620 | Reusing membership when only output order changes

[R618 methods](../r617/README.md) · [WordNet notice and definitions](../r602/README.md) · [R619 contract](../../research/R619.md) · [R620 contract](../../research/R620.md)

R618 changed the set of concepts and the schedule together. Here every paired request asks exactly the same five inclusive WordNet reachability questions on the same graph. Each wide window of 4,096 keys becomes 64 consecutive batches of 64. Both arms receive an update call for every batch. Stable keeps slot order fixed. Churn requests the first 64 lexicographic permutations, restarting at identity in each window. The first appearance of every target stays fixed. This stresses ordered-key reuse without changing which concepts or words recur. These are artificial output requirements and synthetic edits to a real graph. They do not measure natural-language understanding.

## R619 | UNCERTAIN

Mean loaded-graph wall ms per seed, including construction, four streams, index repair, dispatch, queries and cache clearing. The residual includes output materialization and clearing. Each method uses one pinned fork per seed and schedule. All membership information is invalidated on graph changes.

| Order | Method | Index | Edits | Target setup | Residual | Total |
|---|---|---:|---:|---:|---:|---:|
| Stable | Cached sets | 104.66 | 7.52 | 104.17 | 444.52 | 660.87 |
| Stable | Sparse | 122.34 | 8.58 | 113.56 | 418.41 | 662.89 |
| Churn | Cached sets | 104.50 | 5.97 | 86.02 | 427.06 | 623.56 |
| Churn | Sparse | 91.89 | 5.79 | 124.82 | 497.30 | 719.80 |

The independent oracle reconstructed a mean 794.52 distinct sparse entries per stable stream versus 11,530.13 under churn. This counts pairs of ordered tuple and observed aggregate mask, including newly encountered concept bits. Stable minus churn savings relative to cached sets were +15.66 percentage points [0.82, 30.50] from −0.78% and −16.44% respectively. The paired 95% interval over 12 workload seeds includes effects below the ten-point threshold. Even identical index builders have variable costs. A higher cache entry count alone does not quantify the end-to-end effect. The parent spent 1,076.76 ms extracting and parsing the graph outside timing.

## R620 | Both speed endpoints UNCERTAIN

Twelve fresh churn seeds. Canonical sorts each active tuple, reuses one sparse projection map across its permutations, then compiles a five-slot decoder on demand. Its first 32 entries map the legal output bytes to requested order. Padding completes the Python bytes.translate table. Sorting, construction and byte translation are timed. Output order is restored before the answer leaves the worker. The method assumes five distinct targets.

| Method | Target setup ms | Residual ms | Total ms | Median peak KiB |
|---|---:|---:|---:|---:|
| Cached sets | 85.01 | 400.97 | 593.07 | 163520 |
| Sparse | 105.00 | 487.43 | 685.82 | 163904 |
| Canonical | 130.22 | 406.96 | 639.22 | 163984 |

Total also charges indexing and edits. Canonical saved 6.17% [−14.45, 26.80] versus Sparse and −7.55% [−27.89, 12.78] versus Cached. Both paired 97.5% t intervals include the 10% threshold. The canonical range was 503.62–1,278.01 ms, with no runs excluded. Common extraction and parsing cost 990.28 ms outside timing. Do not pool absolute times between experiments.

Caching by active membership rather than requested order reduced inferred projection entries from 11,511.17 to 795.88 per stream on average. The reduction of about 93% excludes decoder tables and does not imply equivalent memory savings. Sorting, decoder construction and noisy setup costs matter. Keep cached sets as the simple baseline for this workload. Next isolate the cost of recognizing equivalent target tuples before trying a learned policy. No teacher or natural-language advantage follows.

## Verification and replay

R619 normalized the requested outputs to compare 3,342,336 paired positions across the two schedules. R620 checked 3,342,336 more churn positions. All methods in each schedule returned identical bytes. A forward ancestor oracle verified all normalized positions. The R620 decoder fixture independently checks all 120 permutations and 32 answers including reset. Runs use Python integer masks, one logical query at a time and chunks of 64 for byte materialization. Clock uncontrolled. Input generation, process startup, instrumentation snapshots and serialization are excluded. Parent workloads differ between studies and process peaks include inherited pages.

Each results folder contains meta.json for versions and CPU, runs.jsonl.gz with one seed per line, and report.json including total minimum, median and maximum. Within each schedule the raw output field stores one common hex string per stream. Per-arm setup is wall and thread CPU ns. Stream triples record target-update, total wall and thread CPU ns. Edit pairs are parent and reverse changes in ns. Memory triples are RSS, private and peak KiB. The R620 stable key count is the oracle's equivalent count for canonical order on churn inputs, not a separate stable timing run.

From the repository root use fresh paths for collection. To check archived results substitute results/r619 and results/r620 on check commands.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
curl -fLsS https://wordnetcode.princeton.edu/3.0/WNdb-3.0.tar.gz -o /tmp/wn602.tar.gz
python scripts/r619.py results/new619 /tmp/wn602.tar.gz
python scripts/check_r619.py results/new619 /tmp/wn602.tar.gz
python scripts/r620.py results/new620 /tmp/wn602.tar.gz
python scripts/check_r620.py results/new620 /tmp/wn602.tar.gz
```
