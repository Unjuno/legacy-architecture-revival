# R75 train-template lexical diagnostic — r2

Status: **TRAIN-TEMPLATE DESIGN DIAGNOSTIC ONLY; NO H1/H2/H3 RESULT**. This is a reproducibility rerun on the exact template strings in registry draft v6 (different registry metadata hash; same 60 train texts as r1). It uses only 12 train lineages × 5 labels; whole lineages are held out across five GroupKFold folds. No validation/confirmation text is read or scored. No entity-rendered examples or corpus data are generated.

| Diagnostic | Pooled accuracy | Pooled macro-F1 | Fold accuracy range |
|---|---:|---:|---:|
| Word unigram TF-IDF + logistic regression | 90.0% | 89.83% | 80.0–93.3% |
| Character 3–5gram TF-IDF + logistic regression | 93.3% | 93.33% | 80.0–100.0% |

The error matrix shows both simple models classify all 12 D and all 12 F template strings correctly. This indicates strong learnable cues in authored training forms. It does not show H1 success or failure, nor generalization to unseen natural text. Keep the draft out of validation generation until the cue design is revised or the task is explicitly narrowed in a pre-data amendment. No preregistered accuracy or H1 threshold was changed.

Reproduce:

```bash
python scripts/audit_faustus_r75_train_lexical_baseline.py experiments/faustus_r75/template_registry_draft_v6.json
```
