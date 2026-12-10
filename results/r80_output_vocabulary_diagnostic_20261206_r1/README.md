# R80 predicate-symbol overlap diagnostic, r1

Status: **POSTHOC / DESCRIPTIVE ONLY / NO TUNING**. This analysis was defined after the first R80 model-seed outputs were inspected. It does not alter the preregistered H1 gate, determine confirmation access, or provide a semantic-accuracy measure. It uses only the registered five-network fit rows, the already-scored HAILFINDER development rows, and saved development predictions for A seeds 17/23/41 and B seed17. No confirmation or official-test data were accessed.

## Why this diagnostic

Every completed route produced 0/60 numeric answers and syntactically invalid programs. To separate identifier novelty from structural syntax failures, the analyzer counts identifier-like predicate symbols preceding `(` in fit target programs, HAILFINDER gold targets, and generated development programs. It also computes per-row exact symbol-set precision/recall between generated and gold programs. These counts can expose lexical reuse or drift; they do not measure semantic equivalence, grammar validity, or answer quality.

## Observations

The 583 fit targets contain 51 unique predicate symbols. All 759 predicate-symbol occurrences in the 125 HAILFINDER premise targets are unseen in fit (14 unique symbols). In the 62 QE targets, 194/388 occurrences are unseen (13 of 15 symbols; the remaining overlap is dominated by generic `evidence` and `query` forms). Thus this source-network-disjoint split intentionally tests composition over held-out predicate names.

B/pretrained seed17's generated premise predicate-symbol sets have macro per-row precision 0.070 and recall 0.045 against gold; only 15/125 rows contain any gold predicate symbol. 95.2% of B17 generated premise predicate occurrences are unseen in fit. For B17 QE outputs, macro per-row symbol precision/recall are 0.481/0.441 and all 62 rows contain at least one gold symbol, but every QE program is still syntactically invalid and QE exact match is 0/62. The premise and QE routes therefore show different lexical-overlap profiles while both remain unusable in the fixed ProbLog path.

A/random premise outputs contain no exact gold predicate symbols in any of the three seeds (row symbol precision and recall are zero); their generated names mostly come from fit vocabulary. Their QE outputs have some symbol overlap, but exact program match remains zero and the fixed executor rejects all 62 routes per seed. These values are descriptive error profiles only.

The B17 output often contains domain-adjacent surface forms such as `vertical_movement` or `movement` where the HAILFINDER program uses a different predicate identifier. That is compatible with source-network OOD mapping difficulty, but does not establish its cause; target naming conventions, fine-tuning, decoding, and structural generation may all contribute.

## Reproduction

From the repository root, with the archived fit/development data and prediction files available:

```bash
python scripts/analyze_r80_output_vocabulary.py \
  --train-jsonl /path/to/train.jsonl \
  --development-jsonl /path/to/development.jsonl \
  --predictions-jsonl /path/to/predictions_A_random_t5_17.jsonl \
    /path/to/predictions_A_random_t5_23.jsonl \
    /path/to/predictions_A_random_t5_41.jsonl \
    /path/to/predictions_B_pretrained_flan_t5_17.jsonl \
  --output /path/to/vocabulary_diagnostic.json
```

The analyzer uses the literal pattern `(?<![A-Za-z0-9_])([a-z][A-Za-z0-9_]*)\s*\(` and reports its SHA-256. Data and prediction hashes are in `vocabulary_diagnostic.json`. The source has 583 fit rows and 187 HAILFINDER development rows. This is a posthoc diagnostic, not a newly registered decision gate.
