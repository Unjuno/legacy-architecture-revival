# Synthetic resource preflight attempt002

Status: **PASS_ISOLATED_SYNTHETIC_RESOURCE_PREFLIGHT_ONLY**. Each dense/sparse fit seed, parser profile, and lookup profile ran in a fresh worker process. Independent output audit passes. No dataset, WordNet database, MiniLM weights, or paid API was used.

## Isolated measurements

- Dense 12,000 × 384 float32 logistic heads: fit median 0.0356 s (range 0.0285–0.0599); per-worker peak RSS median 176976 KiB (range 175732–177172 KiB); startup/import-inclusive worker wall median 1.28 s. All five converged in three LBFGS iterations.
- Sparse synthetic TF-IDF/logistic heads: fit median 2.084 s (range 1.927–2.432); per-worker peak RSS median 267380 KiB (range 265796–268020 KiB); startup/import-inclusive worker wall median 3.61 s. Vocabulary capped at 50,000; 5–7 solver iterations.
- spaCy 3.8.0: model initialization 0.316 s after Python/library imports; 40 warm routes median 4.836 ms; worker wall including process startup 3.42 s; worker peak RSS 391520 KiB.
- Integer-set positive membership path (all 2,000 synthetic query pairs hit): 10k/15k entries 0.177 ms; 100k/150k 0.294 ms; 1M/1.5M 1.419 ms. Lookup worker peak RSS 363784 KiB. Set-table size is shallow and excludes integer objects. No miss path, WordNet query, or index setup was measured.

## Limits

The random feature distributions and text are not WHiC. Fit timers exclude generation of synthetic rows and process startup; worker wall includes both. The dense 384-d vectors test only head fitting and exclude MiniLM extraction/tokenization/weights. Sparse TF-IDF excludes real data reading and train/dev processes. Set lookup is not WordNet retrieval. The parser uses only two author-written sentences. No full H1 route, coverage, accuracy or inference comparison was measured. Full five-seed project budget remains incomplete and data access remains gated; H1/H2/H3 are `NOT_RUN`. No energy meter was available.

Attempt001 timing results remain preserved but were reclassified partial because its per-arm RSS was not isolated. See [attempt001](../natlog_synthetic_resource_preflight_20261210_attempt001/README.md) and [amendment001](../../research/NATLOG_SYNTHETIC_RESOURCE_PREFLIGHT_AMENDMENT_001_20261210.md).
