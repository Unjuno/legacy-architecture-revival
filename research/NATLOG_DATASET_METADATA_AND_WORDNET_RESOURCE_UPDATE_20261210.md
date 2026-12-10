# NatLog data metadata and WordNet resource update

Date: 2026-12-10. Status: **METADATA_ONLY_PLUS_LOCAL_RESOURCE_PROFILE; NO_H1_DATA_ACCESS**.

## WHiC metadata-only recheck

At the pinned author repository https://github.com/yogarshi/WHiC/tree/d3847c4009874017b39680d942755ebfcd0f6965, the complete Git tree and license endpoint were queried without reading file contents. The repo metadata reports CC BY-SA 4.0. Blob sizes and IDs match the prior source screen:

| Split | Bytes | Git blob ID |
|---|---:|---|
| train.tsv | 1,521,231 | a504076cb1a35cebac32ea11bf6bd2984c58bb91 |
| dev.tsv | 162,799 | 218291676128b058fb5553a89cb4e78d9274d597 |
| test.tsv | 538,693 | a9dd732235283264736cb91349d76cdfab85a4b6 |
| **Total** | **2,222,723** | |

The primary WHiC paper reports 22,781 examples and a 70/5/25 pair-disjoint split. This agrees at the whole-resource scale with two contexts per pair, but no row count, content, duplicate, reversed-pair, or exact split count was independently verified. No payload bytes were fetched. The repository tree is small (about 2.22 MB decimal) relative to the proposed float32 feature cache.

Using the synthetic MiniLM attempt001 throughput of 120.72 pair rows/s, mechanically extrapolating to 22,781 pairs gives about 188.7 s of target feature extraction; 75% train+dev would be about 141.5 s and the 25% test portion about 47.2 s if extracted only after model freeze. This assumes the synthetic contexts' token lengths and throughput transfer to WHiC and is not a measured WHiC budget. A full 22,781×768 float32 cache would be 69,983,232 bytes (~66.7 MiB). This excludes feature-generation details, parser route, duplicate filtering, training convergence, tuning, prediction, statistics, storage overhead, and any unique-context length shift. Do not treat it as a total pipeline estimate.

## WordNet 3.0 resource profile

Princeton's official license page grants use/copy/modify/distribution without fee, subject to preserving the full copyright notice and disclaimer on every copy, including internal-use modifications, and prohibits Princeton name use in advertising. The required notice is retained in the [WordNet attempt002 result](../results/natlog_wordnet_lookup_resource_preflight_20261210_attempt002/LICENSE_NOTICE.txt). The version-specific official database-only archive is 10,518,425 bytes, HTTP 200, ETag "a07f99-42fe72e257440", SHA-256 658b1ba191f5f98c2e9bae3e25c186013158f30ef779f191d2a44e5d25046dc8. Its nine DB files expand to 35,336,540 bytes. The current-version page's HEAD returned 403; the versioned 3.0 directory/archive and official license page were accessible.

Attempt001 failed before any query because NLTK's reader requires the absent lexnames auxiliary file. Amendment002's minimal project reader parsed the 117,798 noun lemmas, 82,115 noun synsets and 84,427 hypernym/instance-hypernym edges in 0.530 s total, with 54,780 KiB peak RSS. A 10-pair/10,000-repeat warm cache profile reported 0.00169 ms median and 0.00704 ms p95; it is cache-heavy, not unique-lemma throughput. All ten pairs returned structured categories. Exact per-pair expected labels were not fully preregistered; their post-run review is exploratory only. This does not qualify static route coverage or accuracy.

## Decision / next gate

- WHiC metadata and file-size verification: PASS_METADATA_ONLY.
- WHiC payload / row integrity / reversed-pair audit: NOT_RUN; no payload access.
- WordNet archive integrity/license/resource: PASS_LOOKUP_RESOURCE_PROFILE_ONLY.
- WordNet semantic mapping adequacy: NOT_RUN_CONFIRMATORY; relation-label review is exploratory.
- H1/H2/H3 and full pipeline budget: NOT_RUN.

Before any WHiC/FraCaS access, implement explicit static fallback and multi-sense conflict policies, freeze exact expected semantic cases before any new test, decide whether the custom DB reader is adequate, and design a non-coercive row/rights/leakage audit. Do not turn metadata sizes or warm lookup throughput into an accuracy or end-to-end efficiency claim. Overall research remains **ACTIVE / NOT COMPLETE**.

## 16k-pair MiniLM resource projection (2026-12-10)

A separately preregistered data-free attempt002 used 16,000 synthetic target-context pairs and the pinned MiniLM snapshot. Extracting 32,000 target vectors (batch 32, max length 128) took 137.56s at 232.62 contexts/s; the 49,152,000-byte float32 pair cache had SHA-256 `e9331bb8fbadc5017c3b48993ac12e27262e34fbbb2301a8a67e386a6420967d`. Five `lbfgs`, `C=1`, `tol=1e-4`, `max_iter=2,000` heads on balanced random labels converged in 35.61s total (272–334 iterations). Combined wall time was 173.93s and process peak RSS 626,584 KiB. A linear 5,695-pair test-feature phase projection is 48.96s, yielding about 223s for these synthetic B features and five heads across fit and score phases.

This makes the MiniLM feature/head slice look feasible under the 60-minute phase cap; it does not establish convergence on WHiC labels, actual sequence lengths, leakage filtering, C sparse-head cost at scale, parser/WordNet route, FraCaS scope coverage or full joint memory. H1 remains NOT_RUN. See [amendment](NATLOG_WHIC_RESOURCE_PROJECTION_AMENDMENT_001_20261210.md) and [attempt002](../results/natlog_minilm_resource_projection_20261210_attempt002/README.md).
