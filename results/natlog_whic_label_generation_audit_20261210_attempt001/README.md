# WHiC label-generation proxy audit attempt001

Date: 2026-12-10. Status: **PASS_AGGREGATE_PROXY_DIAGNOSTIC; EXPLORATORY.** Train/dev only; test was not fetched or read. The audit plan and code were drafted before the diagnostic, but were not committed/hash-frozen before execution; do not call this confirmatory.

## Primary-source result

Vyas & Carpuat (2017), *Detecting Asymmetric Semantic Relations in Context: A Case-Study on Hypernymy Detection*, DOI [10.18653/v1/S17-1004](https://doi.org/10.18653/v1/S17-1004), §2.1 defines positive as the contextual left word meaning entailing the right meaning. Section 2.3 derives positives from WordNet hypernym-synset links and their usage examples, then creates two negative families: (3) context/hypernym-example permutations between positive examples and (4) exact direction flips of each positive. The paper reports 5,239 positives, 12,303 permutation negatives, and 5,239 flipped negatives. It states split sets have different word pairs. The public TSV has only a binary label, not source-negative subtype. The public author repository at pinned commit `d3847c4009874017b39680d942755ebfcd0f6965` contains the data and README, not the generator implementation.

## Exact counterpart proxy

After excluding the one cross-split unordered target-pair group and using the preceding fit's parser locator and common noun/noun gate, all 3,517 eligible train positives and all 273 eligible dev positives had an exact swapped positive counterpart among label-0 examples. This is consistent with Step 4's prescribed flip construction. It is not proof of origin for each row; the independently observed proxy class counts are:

| Split | Label-0 row proxy | Count |
|---|---|---:|
| Train | Exact reversed positive counterpart | 3,517 |
| Train | No exact counterpart found | 7,968 |
| Dev | Exact reversed positive counterpart | 273 |
| Dev | No exact counterpart found | 1,085 |

The proxy is conservative and non-exhaustive: Step-4 counterparts could be absent from the split or excluded by grouping/POS filters; nonmatches mix permutation negatives and missing flips. No exact Step-3 source recovery was attempted.

On dev label-0 rows, B seed7301 predicted negative for 272/273 exact-flip proxies and 1,002/1,085 nonmatches; C seed7301 predicted negative for all 1,358 label-0 rows. The overall positive label remains 273 rows; B correctly classified 33 positives and C classified one positive, so C's 83.32% accuracy is a majority-class artifact rather than semantic competence.

## Interpretation

WHiC is a useful challenge for contextual direction and sense sensitivity, but its labels are mechanically derived from WordNet and not independently judged for every generated negative. This audit supports the negative-generation mechanism described in the paper; it does **not** establish that every Step-3 negative is semantically false under the specific example contexts. WordNet all-senses relation lookup is not equivalent to the task's example-selected synset relation. The registered A/B/C screen also changes execution mechanisms, so it is not an H1 test. WHiC H1 remains NOT_RUN; a separate WiC H1 experiment in the project is `FAIL`. H2/H3 were not tested here. Overall goal ACTIVE / NOT COMPLETE.
