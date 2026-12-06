# R75 train-template lexical diagnostic r1

Status: **TRAIN-TEMPLATE DIAGNOSTIC ONLY / NOT H1 / NO CORPUS ROWS** (2026-12-06).

The existing diagnostic script was run on candidate v8 r6. It extracts only the 12 registered training lineages (60 template strings, one per lineage/label), substitutes generic argument tokens, and evaluates 5-fold GroupKFold splits by whole lineage. It uses fixed C=1 word-unigram TF-IDF and character 3–5-gram TF-IDF logistic regression. Validation and confirmation templates are not feature inputs or fitting/evaluation examples; no benchmark rows, labels or model outputs were read or created.

- Word unigram TF-IDF: pooled OOF accuracy 0.9167; macro-F1 0.9150.
- Character 3–5-gram TF-IDF: pooled OOF accuracy 0.9500; macro-F1 0.9498.
- There are 60 predictions per model across five folds; no confidence interval is registered or claimed.

This high train-template separability is a descriptive risk signal: lexical/character cues may make the five label definitions easy to distinguish even across held-out training lineages. It does not estimate held-out validation performance, prove semantic correctness, replace the independent human review of 140 exact forms, establish H1, or authorize changes to the frozen candidate or thresholds. Preserve as a candidate-design diagnostic only.

Reproduce:

```bash
python scripts/audit_faustus_r75_train_lexical_baseline.py experiments/faustus_r75/template_registry_candidate_v8_r6.json
```

The exact machine output and hashes are in `diagnostic.json` and `SHA256SUMS`.
