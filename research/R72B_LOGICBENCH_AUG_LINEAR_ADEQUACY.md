# R72b LogicBench(Aug) grouped linear-baseline adequacy screen

Registered 2026-12-06 after the successful R72a preflight and before fitting any model. Status: **EXECUTED / FAIL_ADEQUACY**. This is a train-only baseline adequacy screen, not an H1/H2/H3 experiment. No `LogicBench(Eval)` bytes were accessed.

## H / T / D / C / U

- **H:** A fixed sparse word/character logistic classifier can attain sufficient answer quality on a context-grouped holdout of the eight LogicBench propositional-rule augmentation families to serve as a modest lightweight baseline for a later rule-executor study.
- **T:** Use the exact eight archived `propositional_logic` Aug JSON files in R72a r2. Input is `axiom`, context, and question; target is the provided yes/no answer. Group all questions with the same normalized context together. Assign each group to train or validation deterministically: `int(SHA256("R72b-20261206-v1\0" + relative_family_path + "\0" + normalized_context),16) mod 5 == 0` goes to validation; all others to train. Fit the fixed combined TF-IDF word 1–2-gram / character 3–5-gram logistic model with `C=1`, `class_weight=balanced`, `solver=liblinear`, and `max_iter=1000`; no tuning. Score the held-out questions once. Bootstrap accuracy over validation context groups with 10,000 draws, seed `7202026`. Save source/group/input hashes, model artifact, per-question gold/prediction without text, per-family metrics, environment and a separate verifier output.
- **D:** `PASS_ADEQUACY` only if overall validation accuracy is at least 95%, each of the eight rule families is at least 90%, the cluster-bootstrap 95% lower bound is at least 95%, and there are no group leaks, missing/extra predictions, source hash mismatches, or verifier errors. Otherwise `FAIL_ADEQUACY`; no retraining, tuning, or alternate split on these rows. This gate decides only whether this linear model is an adequate candidate comparator for later planning.
- **C:** The Aug data are synthetic, pattern-labeled and template generated. Random context holdout can share sentence templates, entities, or lexical families across partitions; it is not family/template OOD. The small per-rule sample count creates wide uncertainty. The text format may expose the rule and majority answer distribution.
- **U:** No human-Eval accuracy, symbolic executor accuracy, H1/H2/H3 outcome, full-path cost advantage, natural language generalization, or historical cause is measured. A PASS does not establish that the linear model is an adequate *strong* comparator for any human Eval study; a FAIL does not reject the dataset or classical mechanisms.

## Source and access boundary

- Input files are exclusively the eight `data/LogicBench(Aug)/propositional_logic/*/data_instances.json` files already pinned and retained in R72a r2.
- No additional network retrieval is needed. Do not read paths under `data/LogicBench(Eval)/` or the HF mirror.
- Source files are MIT-licensed per the author README; retain attribution and the license.
- Use a fresh immutable output archive. If a scorer fails after fit begins, preserve it and do not rerun on the same rows.

## Implementation and reproduction

Commit the runner and independent audit before fitting. The execution environment available for this run is Python 3.12.14, scikit-learn 1.8.0, NumPy 2.3.5 and SciPy 1.17.0. Record the complete environment in the output archive. Reproduction in another compatible environment may produce small solver-level differences; the frozen split and gate stay fixed:

```bash
. /tmp/r40b-venv/bin/activate
python scripts/run_r72b_aug_adequacy.py --output results/r72b_logicbench_aug_adequacy_20261206_r1
python scripts/verify_r72b_aug_adequacy.py --output results/r72b_logicbench_aug_adequacy_20261206_r1
```

The independent verifier checks split grouping, source and artifact hashes, prediction identity/coverage, accuracy, and bootstrap intervals. It must not access the official human-verified evaluation files. The overall research objective remains **ACTIVE** regardless of this screen.

## Outcome

The fixed model scored **88.65%** over 960 held-out QA rows in 239 held-out context groups; the 10,000-draw context-cluster bootstrap 95% CI is **86.30–90.69%**. It failed the frozen 95% overall gate and its interval gate. The family results are: bidirectional dilemma 100.0% (152 rows), commutation 100.0% (92), constructive dilemma 100.0% (128), destructive dilemma 98.28% (116), disjunctive syllogism 72.50% (120), hypothetical syllogism 81.45% (124), material implication 85.16% (128), and modus tollens 68.00% (100). Independent verification passes with zero discrepancies. No tuning or second fit was performed. The persisted model and prediction rows contain no raw question/context strings. See [the immutable run archive](../results/r72b_logicbench_aug_adequacy_20261206_r1/README.md).

This result establishes only that this sparse linear model is inadequate under this split and gate. The concentration of errors in several negation/implication/disjunction families motivates an independent label-semantics audit before selecting a rule-executor experiment; it does not establish a mechanism-specific weakness or validate the authors' labels.
