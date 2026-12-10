# R61 H2 post-hoc error localization

Recorded 2026-12-06 after the registered development decision. This is a descriptive analysis of the already-opened R61 development predictions only. It did not fit a model, change a threshold, read confirmation data, or authorize another R61 run.

## Question and method

The registered soft-label sparse student (C) missed its development answer-accuracy gate by 24.92 percentage points against the MiniLM teacher (B). To characterize where that gap appears, this analysis joined the archived `fact_predictions.jsonl` predictions to the corresponding development facts and grouped exact fact-label accuracy by the generator's frozen `(relation, template_id)` fields. It used seed 17 for the template localization because the same three fitted seeds made identical predictions on this split; all three seeds' aggregate scores remain as registered. Raw text was not inspected or retained by this analysis. The archived feature/prediction artifacts and source files remain hash-pinned in the run summary.

## Descriptive result

| Relation/template stratum | B teacher fact accuracy | C transferred sparse student fact accuracy |
|---|---:|---:|
| parent_of / 6 | 100.0% | 100.0% |
| parent_of / 7 | 100.0% | 100.0% |
| part_of / 6 | 100.0% | 100.0% |
| part_of / 7 | 99.6% | 0.2% |
| located_in / 6 | 89.9% | 0.0% |
| located_in / 7 | 100.0% | 99.6% |
| works_for / 6 | 100.0% | 100.0% |
| works_for / 7 | 100.0% | 99.8% |

The transferred student is near-perfect on six of eight relation/template strata, but almost completely swaps the part_of/template-7 and located_in/template-6 strata. The teacher is also weakest on located_in/template-6 (89.9%), although that does not explain the student's complete failure there. Across all dev facts, C's fixed class confusion is concentrated in part_of and located_in; the direct-supervision sparse control shows a related failure on located_in. Since the held-out split is defined by unseen template IDs, this pattern is consistent with poor transfer across surface forms for the sparse bag-of-word/character representation. It is also compatible with a generation/label alignment issue or a template-specific semantic difficulty; this post-hoc grouping cannot distinguish those explanations.

## Interpretation boundary

- H2 remains **FAIL development adequacy / NOT_RUN confirmation** for the registered sparse student. No status is upgraded.
- This does **not** prove that sparse models generally fail, that distillation is ineffective, or that historical FAUSTUS failed because of representation quality.
- No template edits, dev-based model selection, or R61 confirmation scoring are permitted based on this diagnostic. Any follow-up needs a fresh preregistration, fresh seed/template families, and an independently audited label oracle.
- The result only localizes this archived gap on this synthetic four-relation task. It does not measure complete-path speed or capacity for the failing student.

## Reproduction

From the repository root, the following read-only snippet reproduces the table from the archived dev fact predictions and generated dev rows:

```python
import json
from collections import defaultdict

stories = {r['story_id']: r for r in map(json.loads, open('results/r61_faustus_transfer_20261205_r1/data/development.jsonl'))}
preds = list(map(json.loads, open('results/r61_faustus_transfer_20261205_r1/h2_dev_attempt_002/fact_predictions.jsonl')))
for method in ('B', 'C'):
    cells = defaultdict(lambda: [0, 0])
    for p in preds:
        if p['seed'] != 17:
            continue
        sid = p['fact_id'].rsplit('-f', 1)[0]
        f = next(f for f in stories[sid]['facts'] if f['fact_id'] == p['fact_id'])
        cell = cells[(f['relation'], f['template_id'])]
        cell[0] += p[method] == p['gold']
        cell[1] += 1
    for key, (correct, total) in sorted(cells.items()):
        print(method, key, correct / total, total)
```

