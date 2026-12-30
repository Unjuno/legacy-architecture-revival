# R75 train-template lexical diagnostic — r3

Status: **TRAIN-TEMPLATE DESIGN DIAGNOSTIC ONLY; NO H1/H2/H3 RESULT**. The canonical v7 registry binds the current audit specification correctly. This diagnostic uses only the 60 training-split template strings in 12 train lineages × 5 labels; GroupKFold holds out entire lineages. No validation or confirmation text is loaded or scored, and no examples or corpus rows are generated.

| Diagnostic | Pooled accuracy | Pooled macro-F1 | Fold accuracy range |
|---|---:|---:|---:|
| Word unigram TF-IDF + logistic regression | 90.0% | 89.83% | 80.0–93.3% |
| Character 3–5gram TF-IDF + logistic regression | 93.3% | 93.33% | 80.0–100.0% |

Both models classify all 12 D templates and all 12 F templates correctly. This is evidence of learnable cues in the authored training wording, not a result for FAUSTUS or general language understanding. Keep v7 out of data generation until the semantic reviews and cue concern are addressed.

Reproduce:

```bash
python scripts/audit_faustus_r75_train_lexical_baseline.py experiments/faustus_r75/template_registry_draft_v7.json
```
