# R72b grouped sparse-linear adequacy screen

**Decision: `FAIL_ADEQUACY`; independent verifier: PASS.** This is an Aug-only baseline screen and is not an H1/H2/H3 result. No official `LogicBench(Eval)` file was accessed. The model was fit once under the frozen protocol; no tuning or alternate split was attempted.

## Result

The fixed word/character TF-IDF logistic classifier scored **88.6458%** on 960 validation questions grouped into 239 context groups. A 10,000-draw context-cluster bootstrap gives a 95% percentile interval of **86.2971–90.6904%**, with seed 7202026. Both the overall score and interval lower bound miss the registered 95% gates.

| Rule family | Validation rows | Accuracy |
|---|---:|---:|
| bidirectional dilemma | 152 | 100.00% |
| commutation | 92 | 100.00% |
| constructive dilemma | 128 | 100.00% |
| destructive dilemma | 116 | 98.28% |
| disjunctive syllogism | 120 | 72.50% |
| hypothetical syllogism | 124 | 81.45% |
| material implication | 128 | 85.16% |
| modus tollens | 100 | 68.00% |

The failures concentrate in several implication, negation and disjunction patterns; that descriptive pattern motivates a data-semantics audit. It does not establish a classical-mechanism weakness. The dataset is generated and templates may be shared across random context groups, so this is not a template-OOD test.

The original independently recomputed verifier passes with zero errors. A later audit correction added manifest checks and reloaded-model prediction replay. Its first invocation (audit r2) failed because the verifier compared an internal feature string against the intentionally text-free prediction record; the reloaded model itself reproduced all 960 labels. That false audit failure is preserved. The corrected r3 verifier passes with zero errors, including model replay and six archive-file checksums. See [audit correction](INDEPENDENT_AUDIT_CORRECTION.md). `predictions.jsonl` stores hashes and labels only, with no text. `model.joblib` is the fitted model. `summary.json` records the Python/library/platform versions. Model bytes, predictions, bootstrap samples, and independent verification are retained in this immutable archive.

## Reproduction

From the repository root with the preregistered environment:

```bash
. /tmp/r40b-venv/bin/activate
python scripts/run_r72b_aug_adequacy.py --output results/r72b_logicbench_aug_adequacy_20261206_r1
python scripts/verify_r72b_aug_adequacy.py --output results/r72b_logicbench_aug_adequacy_20261206_r1
```

The runner refuses to overwrite an existing archive. Evaluation files remain unopened.
