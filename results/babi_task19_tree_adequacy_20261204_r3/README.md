# bAbI Task 19 tree/forest comparator adequacy r3

Status: **COMPARATOR_ADEQUACY_FAIL**, independently **TREE_AUDIT_PASS**. This is a train-only grouped OOF adequacy screen for one sparse parsed-fact/query feature map, not an H3 comparison or an evaluation of bAbI's official validation/test splits.

## Registered question and decision

The frozen criterion was whether the best conventional tree/forest family averaged at least 95% exact two-direction answer accuracy across five story-grouped OOF folds on the 9,000-example training member. Only `qa19_train.txt` was extracted. The official validation and test members were not opened. The threshold was not changed after results.

| Candidate | Mean exact OOF accuracy | 95% story-bootstrap CI |
|---|---:|---:|
| Decision tree, depth 16 | 13.39% | 12.70–14.09% |
| Unrestricted decision tree | **20.86%** | **20.02–21.71%** |
| ExtraTrees, 64 trees, max 64 leaves | 18.89% | seed-specific intervals in `summary.json` |
| RandomForest, 64 trees, max 64 leaves | 18.71% | seed-specific intervals in `summary.json` |

The unrestricted decision tree is the best candidate but is 74.14 percentage points below the registered adequacy gate. The comparator family therefore fails; the official validation/test splits remain closed for this candidate. This does not show the classical mechanism is intrinsically limited: the feature map contains only parsed edge identities plus source/target and does not learn representations. Nor does the result establish historical causes or test H1/H2/H3.

## Reproduction and audit

The train member contains 9,000 examples in 9,000 stories. Five `GroupKFold` splits were run with the frozen feature construction. Four candidate configurations produced 72,000 OOF predictions in total: one prediction per example for the two decision trees, plus three seeds for each of the two forest families. The run used Python 3.12.14, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0, one CPU thread, and an AMD EPYC 9V74 80-Core Processor. Total wall time was 32.77 s; process peak RSS was 188,124 KiB; all 40 fold models total 48,240,890 bytes.

The independent verifier reloads all 40 models, re-creates the story-grouped folds, recomputes every OOF prediction, and checks fold membership, prediction labels, model sizes and hashes. It reports `TREE_AUDIT_PASS`, 72,000 rows, zero failures. The run-level adequacy result remains FAIL. See `summary.json`, `environment.json`, `oof_predictions.jsonl`, `fold_checkpoints.jsonl`, `models/`, and `SHA256SUMS`.

Reproduce at frozen runner commit `068c3d4256e893476e82388d1aa00096779c6903`:

```bash
python experiments/babi_task19/tree_adequacy.py \
  --run results/babi_task19_tree_adequacy_20261204_r3 \
  068c3d4256e893476e82388d1aa00096779c6903
python scripts/verify_babi_tree_adequacy.py \
  --run results/babi_task19_tree_adequacy_20261204_r3
```

Protocol: [`research/R3_BABI_TASK19_TREE_ADEQUACY_PLAN.md`](../../../research/R3_BABI_TASK19_TREE_ADEQUACY_PLAN.md). This screen is complete; the overall research goal remains active. The next bAbI work, if pursued, needs a separately preregistered feature/representation hypothesis rather than further tuning of this viewed OOF candidate family.
