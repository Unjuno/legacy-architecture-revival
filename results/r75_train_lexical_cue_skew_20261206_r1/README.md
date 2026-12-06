# R75 train-only lexical cue skew r1

Status: **TRAIN-TEMPLATE DESCRIPTION ONLY / NO CORPUS ROWS / NO H1 RESULT** (2026-12-06).

The analysis uses only the 60 candidate v8 r6 templates from its 12 training lineages. It does not use validation/confirmation sentence forms as parser inputs, features, or scored examples, and it does not change the candidate registry or any H1 threshold.

## Findings

- 146 unique normalized unigrams occur in the 60 training templates; 103 appear in templates for only one relation label within this training subset.
- Strongest repeated exclusive terms include `individual` (6/12 I templates), `narrower` and `superclass` (4/12 D each), `admissible`, `allowed`, `every`, and `must` (3/12 C each), and `recorded` (4/12) / `actual` (3/12 F).
- C/F shared terms include `value` (4/12 C, 9/12 F), `slot` (6/12 C, 7/12 F), and `relation` (5/12 C, 6/12 F). The prominent C/F discriminators in this small authored sample are therefore universal/admissibility language for C and actual/recorded language for F.

These counts help explain why simple lexical models can distinguish the authored training forms. They do not establish leakage into held-out lineages, semantic entailment, naturalness, reviewer acceptance, or validation performance. They are descriptive counts from 12 hand-authored lineages and must not be used to change the frozen H1 thresholds after evaluation.

Reproduction in the locked R75 environment:

```bash
/tmp/r75env/bin/python scripts/analyze_faustus_r75_lexical_cues_train_only.py experiments/faustus_r75/template_registry_candidate_v8_r6.json
```

The exact output and script are archived here. `SHA256SUMS` records their hashes.
