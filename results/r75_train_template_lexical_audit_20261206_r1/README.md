# R75 train-template lexical diagnostic — r1

Status: **DESIGN DIAGNOSTIC ONLY; NO H1/H2/H3 RESULT**. A fixed word/character TF-IDF logistic baseline was fit and scored using only the 60 train-split template strings (12 lineages × 5 labels). Entire lineages were held out in five GroupKFold folds. Validation and confirmation template strings were not read for fitting, model selection, or scoring. No entity-rendered examples, corpus rows, query graphs, or model outputs were created.

Results:

| Diagnostic | Pooled accuracy | Pooled macro-F1 | Fold accuracy range |
|---|---:|---:|---:|
| Word unigram TF-IDF + logistic regression | 90.0% | 89.83% | 80.0–93.3% |
| Character 3–5gram TF-IDF + logistic regression | 93.3% | 93.33% | 80.0–100.0% |

Word unigram classified all 12 D and 12 F templates correctly; character n-grams classified all 12 D and F templates correctly. This is strong evidence that the authored train templates contain readily learnable label cues. It does not show that those cues persist in fresh text, that MiniLM scores similarly, or that an H1/H2/H3 criterion passes. It is a small 12-lineage diagnostic and its fold range is wide.

Decision: keep the current full registry in DRAFT and do not generate validation/confirmation data from it. The lexical-cue concern needs redesign/review before any model experiment. Do not change the preregistered accuracy or H1 thresholds based on this screen.

Reproduce:

```bash
python scripts/audit_faustus_r75_train_lexical_baseline.py experiments/faustus_r75/template_registry_draft_v5.json
```

The JSON contains per-fold scores, confusion matrices, software and input/script hashes. The diagnostic uses templates only and does not render examples.
