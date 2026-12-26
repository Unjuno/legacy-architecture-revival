# R118 candidate-ambiguity diagnostic (post hoc)

Status: **descriptive analysis of an already-scored development split; not confirmatory and not used to tune a test result**.

## Purpose

R118's table predictor was better than its kNN table prior, yet neither had a reliable exact-DFA recovery advantage. This analysis groups the same development examples by size of the fixed grammar-consistent candidate set. The count bins (1, 2–8, 9–64, 65+) are descriptive summaries selected after the primary results; their boundaries carry no registered hypothesis.

## Findings

The candidate count is identical across MLP seeds because the grammar and observed memberships are fixed. Of 512 tasks, 162 have one consistent candidate and 350 have multiple. Candidate count median is 4, maximum 1,067. A, MLP and kNN all recover all 162 unique-candidate cases, as expected from the fixed consistency filter and inclusion of the target.

| Candidate count | Tasks | A correct | MLP-high correct (seeds 17 / 23 / 41) | kNN-high correct | Mean 1/n reference |
|---|---:|---:|---:|---:|---:|
| 1 | 162 | 162 (100%) | 162 (100%) each | 162 (100%) | 100% |
| 2–8 | 191 | 62 (32.5%) | 72 (37.7%) / 67 (35.1%) / 63 (33.0%) | 66 (34.6%) | 32.4% |
| 9–64 | 103 | 4 (3.9%) | 6 (5.8%) / 3 (2.9%) / 5 (4.9%) | 7 (6.8%) | 5.8% |
| 65+ | 56 | 0 (0%) | 0 (0%) / 0 (0%) / 1 (1.8%) | 2 (3.6%) | 0.7% |

The per-task uniform-candidate reference averages `1 / candidate_count` over the full set to 44.97%. Classical A scores 44.53%; MLP high is 45.12–46.88%; kNN high is 46.29%. This reference is the expected hit rate only under a uniform prior among consistent candidates. It is **not** asserted as a formal upper bound when training information or the task-generation process changes posterior odds. Descriptively, observed accuracy is close to the uniform-candidate reference, while the models' task-level wins and losses are mixed. This is consistent with ambiguity limiting exact reconstruction, but does not prove it is the only bottleneck.

## Decision relevance

The subset with 2–8 candidates is where a learned ranking might be worth testing; current seed results vary and the difference is unresolved. For 9+ candidates, all methods rarely recover the exact language. A useful next experiment should test whether spending additional membership queries adaptively reduces ambiguity more efficiently than random extra queries, with candidate filtering and the oracle executor fixed. If that does not improve recovery at a measured cost, a grammar-constrained direct decoder can be compared on fresh data. Do not reuse this R118 dev set for confirmation.

Reproduction: `python scripts/analyze_r118_candidate_ambiguity.py --results results/r118_dfa_classical_knn_transfer_20261226_attempt001/run001/dev_results.json --out results/r118_dfa_classical_knn_transfer_20261226_attempt001/run001/ambiguity_diagnostic.json`.
