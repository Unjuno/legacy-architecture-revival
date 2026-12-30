# R75 v8 r7 Parser A train-template diagnostic — attempt 001

Status: **PRE-EVALUATION PARSER DIAGNOSTIC / NOT A VALIDATION RESULT / NO CORPUS ROWS** (2026-12-06).

## H / T / D / C / U

- **H:** The current fixed Parser A v2 source rules can recover the registered label and directed source/target roles on most exact forms from the 12 r7 training lineages when whole lineages are held out in a descriptive fold report.
- **T:** Run `scripts/audit_faustus_r75_parser_a_train_only_v2.py` on registry v8 r7. It extracts only lineages marked `train`, substitutes fixed synthetic IDs for `{a}` / `{b}`, applies the fixed rules, and reports five GroupKFold partitions by training lineage. No rule is tuned within folds.
- **D:** Report label coverage, label accuracy among covered forms, direction accuracy, exact directed-edge accuracy, and fold variation descriptively. No H1 gate is applied.
- **C:** The rules were developed with train-template diagnostics; high scores can reflect adaptation to authored forms. Lexicalized relation semantics can be necessary meaning rather than a shortcut. These exact templates have not received the independent review required for any data generation.
- **U:** This does not measure held-out validation, natural text, story-level candidate-collision answers, model quality, speed, H1/H2/H3, or historical causation.

## Results

On 60 forms across 12 train lineages, label coverage was **100%**, label accuracy was **91.67%**, direction accuracy was **90.00%**, and exact directed-edge accuracy was **90.00% (54/60)**. The five fold exact-edge accuracies were **93.3%, 73.3%, 100%, 90.0%, and 100%**. There were no parser abstentions. Label confusions were I→F (1), D→F (2), F→I (1), and F→S (1); the other label predictions were correct. The six incorrect exact edges include both wrong labels and source/target reversals; see the full per-row JSON for the exact breakdown.

This is not evidence that Parser A meets the preregistered held-out adequacy criteria. GroupKFold only partitions a 12-lineage authored training pool; it does not create independent natural-language evaluation. The lexical TF-IDF screen in the companion archive predicts labels only, so its 91.67%/95.00% accuracies are not directly comparable to Parser A's exact-edge score.

## Reproduction and integrity

Registry v8 r7 SHA-256: `3e9e1ddca1e0c41dbea473c2459bd5e96409d539ebe9f81420d7e041ca78dd50`. Python 3.12.14 / scikit-learn 1.8.0, CPU. The JSON binds the registry and parser script hashes; `SHA256SUMS` covers the report and raw JSON.

```bash
/tmp/r75env/bin/python scripts/audit_faustus_r75_parser_a_train_only_v2.py experiments/faustus_r75/template_registry_candidate_v8_r7.json > results/r75_v8r7_parser_a_train_diagnostics_20261206_r1/parser_a.json
```

The parser code is also the Parser A implementation imported by the gated H1 runner. No corpus examples, development rows, confirmation rows, or model outputs were created or accessed. The registry remains draft; all 140 independent semantic reviews are pending.
