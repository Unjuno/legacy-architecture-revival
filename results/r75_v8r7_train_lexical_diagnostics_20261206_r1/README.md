# R75 v8 r7 train-template lexical diagnostics — attempt 001

Status: **DESIGN DIAGNOSTIC ONLY / NO CORPUS ROWS / H1 NOT RUN** (2026-12-06).

## Question and method

- **H:** Relation-label identity is recoverable from some of the 60 authored sentence forms in the 12 r7 training lineages, even when whole lineages are held out within that training-only diagnostic.
- **T:** Apply the already registered lexical-cue procedure and fixed word-unigram / character 3–5-gram TF-IDF logistic baselines to the 12 train lineages only. GroupKFold holds out whole lineages. Generic placeholders replace entity slots. The companion cue-count script also reads only the 12 train lineages.
- **D:** Report pooled accuracy, macro-F1, fold predictions/confusion matrices, and cue counts descriptively. No shortcut cutoff or H1 gate is applied by this diagnostic.
- **C:** Distinct primitive relations necessarily have distinct semantic vocabulary; a lexically predictive word can express the required meaning rather than constitute leakage. Twelve lineages are a small authored sample, and a model's success on these templates does not establish sentence entailment.
- **U:** This is not corpus evidence, held-out validation, natural-language evaluation, H1/H2/H3, or a test of marker-passing performance. It does not measure independent human judgment.

## Results

The word-unigram baseline obtained **91.67% pooled accuracy / 91.50% macro-F1**. The character 3–5-gram baseline obtained **95.00% / 94.98%** over 60 out-of-fold train-template predictions. No confidence intervals are reported: folds share a small finite set of authored lineages, and the preregistered diagnostic is descriptive.

The cue-count audit found 146 unique normalized unigrams in the 60 training forms, of which 103 occurred only under one label in this training subset (I 15, D 26, S 16, C 32, F 14). C/F share `slot` (6/12 C and 7/12 F templates) and `value` (4/12 C and 9/12 F); C-exclusive repeated terms include `admissible`, `allowed`, `every`, and `must`, while F-exclusive repeated terms include `recorded` and `actual`. These are descriptions of the exact training-form vocabulary, not claims that a human or model cannot infer the relation from other language.

The registry-wide mechanical audit separately reports **142 label-exclusive word types** over all 140 forms. This archive's 103 count is restricted to train forms and is not directly comparable to the registry-wide count. The high train-template classification rates show substantial label information in authored wording and make the blinded semantic review important; they do not themselves establish leakage, invalid labels, or held-out H1 performance. No threshold, candidate wording, or preregistered H1 criterion was changed as a result.

## Data and access boundary

The diagnostic loaded the registry metadata and only the 12 lineages marked `train` for feature input, fitting, and scoring. It did not use validation or confirmation template text, render entities, create corpus examples, fit the MiniLM model, load any evaluation split, or access any confirmation/test data. Registry SHA-256: `3e9e1ddca1e0c41dbea473c2459bd5e96409d539ebe9f81420d7e041ca78dd50`.

## Reproduction

```bash
/tmp/r75env/bin/python scripts/audit_faustus_r75_train_lexical_baseline.py experiments/faustus_r75/template_registry_candidate_v8_r7.json > results/r75_v8r7_train_lexical_diagnostics_20261206_r1/grouped_baseline.json
/tmp/r75env/bin/python scripts/analyze_faustus_r75_lexical_cues_train_only.py experiments/faustus_r75/template_registry_candidate_v8_r7.json > results/r75_v8r7_train_lexical_diagnostics_20261206_r1/cue_counts.json
```

Environment: Python 3.12.14, scikit-learn 1.8.0, CPU. The command outputs, source scripts, and checksum manifest are archived with this report. This attempt is additive; prior candidate diagnostics remain unchanged.
