# R649–653 | What can an independent ontology actually repair?

[Coverage](report.json) · [Abstention](../r650/report.json) · [Masked training](../r651/report.json) · [Edit limits](../r652/report.json) · [Joint decoding](../r653/report.json)

**Decision.** Keep the original sparse output for automatic full-set decisions on this workload. Expose external retrieval as a separate candidate list if a consumer can verify it. The value of human review is unmeasured. A separately acquired ontology raised the representational ceiling by 41 records but did not improve observed complete-set accuracy. The five registered experiments distinguish vocabulary coverage, retrieval, candidate selection, allowable edits and final decoding.

## Scope and sources

Use the [R638 split and WebNLG attribution](../r638/README.md), enriched v1.6 by Castro Ferreira et al., noncommercial research, CC BY-NC-SA 4.0 for derived WebNLG annotations. The [DBpedia contributors' 2016-10 ontology](https://downloads.dbpedia.org/2016-10/dbpedia_2016-10.owl) identifies [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) and GNU FDL in the OWL metadata. The pinned hash is in [R649](../../research/R649.md). Labels and comments are extracted locally. No text, OWL, encoder or vectors are redistributed. The schema was obtained separately from the evaluation targets. WebNLG uses DBpedia, so this is a related domain. This experiment supplies schema entries, without generating new predicates or ontology axioms. No test or development files were opened. These are exploratory reuses of 768 previously evaluated English training records with 66 first-subject groups. Success requires equality of entire modified predicate sets, without arguments, directions or counts of duplicate predicates.

## R649 | Coverage and retrieval

**PASS for representability only.** The R642 sparse model emits 190 types. Among 2,865 ontology property IDs, 123 exactly match existing types. We stripped only the namespace. The remaining 2,742 include 16 of 31 missing types. Of 108 missing predicate occurrences in 78 affected records, 59 became expressible. The ideal ceiling rose from 690 to 731 of 768 (95.18%). This leaves 37 records impossible even with perfect ranking. Exact matching avoids using test examples to invent aliases. Real semantic equivalence was not independently established.

| Retriever | First | First 5 | First 20 | First 100 |
|---|---:|---:|---:|---:|
| Word TF-IDF | 22 | 37 | 42 | 45 |
| Character TF-IDF | 17 | 32 | 42 | 48 |
| MiniLM | 11 | 23 | 33 | 47 |

Counts are correct new predicate occurrences across all 768 records, out of 108 overall or 59 available. At depth one, lexical retrieval found twice as many as dense retrieval. With no abstention each method suggests an unnecessary new ID on all 690 fully covered records. A high ceiling alone gives no operating rule.

## R650–651 | Which candidates should be accepted?

[R650](../../research/R650.md) ranked all schema properties together and required at least 80% top-one training precision on a prefix of at least 20 items. None qualified. All abstained, preserving 267 complete sets. **UNCERTAIN** under the degenerate-interval rule. Always forcing the best external-only suggestion instead gave 1, 2 and 0 exact sets for word, character and dense retrieval. This control forcibly changes every prediction, so all 267 prior successes must be lost. It is a stress test, not a competitive baseline.

[R651](../../research/R651.md) masks subsets of the 123 aligned IDs to simulate novelty in training. A standardized logistic selector sees similarities, margins and channel wins, without the evaluation predicate list. Each of five seeds trained five masked folds. At deployment one accepted ID can be appended or replace the last prediction in an already full set of three. Lexical selection made one correct acceptance per seed. Adding MiniLM made two to four acceptances, two to three correct. No exact set changed from failure to success or vice versa. **UNCERTAIN**, zero observed gain. Even when the new predicate was correct, other missing or incorrect labels remained.

## R652 | Finite edit limits

The table counts additional recoverable records among the 78 affected ones under perfect decisions including abstention. Old-only fixes do not count. Each row pools the retrievers. The first uses full-schema IDF from R651. Other finite depths use R649 external-only IDF.

| Pool | Append or replace last | One insertion, optional arbitrary deletion | Drop any old IDs and add multiple new ones | Also reselect old IDs |
|---|---:|---:|---:|---:|
| R651 first per channel | 2 | 7 | 9 | 20 |
| First per channel | 2 | 7 | 9 | 20 |
| First 5 | 2 | 10 | 16 | 29 |
| First 20 | 2 | 10 | 16 | 32 |
| First 100 | 3 | 12 | 20 | 37 |
| Entire external bank | 4 | 13 | 22 | 41 |

**FAIL for the eight-record target.** [R652](../../research/R652.md) verified the seven-record bound by enumerating top-one edits. For a single insertion to succeed, exactly one gold ID must be external and reachable. Every required old ID must already be present, and no more than one current ID may be extraneous. Wider retrieval cannot fix a missing old ID under that rule. These bounds depend on the prior answers and the action grammar, not on a universal limit of classical reasoning.

## R653 | Joint decoding

[R653](../../research/R653.md) allows several insertions and deletions using the union of five candidates per channel and an independently scored 190-ID bank. The gate is trained again with this broader candidate pool. Scores from the two systems are not guaranteed to be calibrated against each other.

| Channels and answer size | Exact / 768 | New IDs correct / emitted | Micro F1 |
|---|---:|---:|---:|
| Original R642 | 267 | 0 / 0 | .7297 |
| Lexical, original size | 267 | 5 / 9 | .7307 |
| Combined, original size | 267 | 6 / 16.6 | .7302 |
| Lexical, summed size | 232.4 | 7 / 15.2 | .7250 |
| Combined, summed size | 226.4 | 7.2 / 21.8 | .7224 |

Five-seed means. **FAIL** for the registered one-point improvement. Combined retrieval with original size fixed one prior failure and broke one success on average. The paired 95% subject bootstrap interval was −0.375 to +0.373 percentage points, conditional on these seeds. Summing candidate probabilities into the size estimate increased false additions. Even with true size, combined decoding averaged 406.4 exact versus 407 for the R642 oracle-size control. No additional exact-set benefit was established. A next test should distinguish evidence for a new predicate from evidence for deleting a specific old one. Use held-out training subjects for calibration before collecting a new evaluation source.

## Cost and reproduction

Intel Xeon Platinum 8573C, uncontrolled clock, single thread, CPU 2 for R649, R650 scoring and R651/R653 fits. CPU 3 encoded the 123 overlapping descriptions while R649 ran. CPython 3.12.14, SciPy 1.17.0, [R18 dependencies](../../experiments/r18_minilm_h1/requirements.txt). R621 quantized ONNX CPU, batch up to 32, 128-token truncation, pooled float32 vectors cast to float64 for similarity. R649 descriptor encoding took 122.01 s plus 0.47 s initialization. R650 added 8.87 s plus 0.70 s initialization. Word and character fitting on the R649 bank took 29 and 228 ms. Scoring and sorting all 768 queries took 222 and 278 ms respectively. Dense matrix product and sorting took 202 ms **excluding** cached query encoding (38.37 s in R638), so the dense arms require a large online encoder on fresh texts. R653 median selector fit took 276 ms lexical and 367 ms combined. Applying it and reranking cached candidates took 29 and 30 ms. These are component measurements with cached inputs, not an H2 deployment benchmark. No claims about energy or RAM. No paid service.

The numerical R649 and R650 candidate IDs index sorted external-only names. R651 uses the sorted full schema, with −1 for abstention. R653 concatenates sorted train names and sorted full schema while masking known external IDs. R652 flag order follows the four columns above. R651 metrics are accepted, correct new IDs, exact, gains, losses. Timing arrays are ns. Seeds and thresholds are in the linked protocols.

Run with fresh local paths and repository root as working directory. Reuse an R638 cache containing train and test arrays by skipping the first collection command. R651 and R653 check against the archived R650 prior. R652 and verification commands read the original records. Existing reports are compared without overwriting when supplied as scoring output paths.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 RAYON_NUM_THREADS=1
D=$(mktemp -d)
taskset -c 2 python scripts/r637.py "$D/cache" /tmp/r621model "$D/r638" --subject-only
curl -fsSL https://downloads.dbpedia.org/2016-10/dbpedia_2016-10.owl -o "$D/db.owl"
taskset -c 2 python scripts/r649.py "$D/db.owl" "$D/cache" /tmp/r621model "$D/r649"
taskset -c 3 python scripts/encode_r650.py "$D/db.owl" "$D/cache" /tmp/r621model "$D/r650"
python scripts/evaluate_r649.py "$D/db.owl" "$D/cache" "$D/r649/report.json"
python scripts/r650.py "$D/db.owl" "$D/cache" "$D/r649/report.json" "$D/r650/report.json"
python scripts/r651.py "$D/db.owl" "$D/cache" "$D/r651.json"
python scripts/r652.py "$D/db.owl" "$D/cache" "$D/r652.json"
python scripts/r653.py "$D/db.owl" "$D/cache" "$D/r653.json"
python -S scripts/check_r649.py
python scripts/check_r653.py "$D/db.owl" "$D/cache"
```
