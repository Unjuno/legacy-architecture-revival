# R60 FLDx2 safe-Horn scope feasibility

Status: **PREREGISTERED AFTER R59; PRE-RUN AMENDMENT RECORDED BELOW** (2026-12-05). This train-only scope audit responds to R59's predeclared propositional-count failure. It does not relax or supersede R59's `PREFLIGHT_FAIL`.

## Question and rationale

R59 independently verified the pinned train shard's schema and found 5,776 examples in its bounded, nonquantified propositional fragment, below the frozen 10,000-row gate. The official generator and primary paper describe first-order predicate formulas and universally quantified deduction rules. This follow-up asks whether a larger, precisely defined universal-Horn subset is present in enough train examples to justify a distinct later proof-engine comparison.

## H/T/D/C/U

- **H:** A source-grounded, safe universal-Horn fragment in FLDx2 is large and balanced enough to support a future comparison between a marker/unification executor and a trained compact baseline over identical formal inputs.
- **T:** Use only the exact R59 train shard (`146,752,870` bytes; SHA-256 `fd6c71ab50e05c0cc633cb8d7df3b03b9697d3e5afd0651b5460332e7fd2d429`) and skip the same two normalized R58 preview pairs. Implement a recursive-descent parser for the pinned FLD grammar (`¬`, `&`, `v`, `->`, constants, predicates, `(x):` and `(Ex):` quantifiers). A second independently written verifier must parse the same strings and compare independently recomputed classification aggregates, canonical-tree fingerprints, and node/operator counts; neither imports the other. Recognize a record as in-scope only if every premise is a ground signed literal/conjunction, a universally quantified literal/conjunction, or a universally quantified implication; every implication's antecedent is a conjunction of literals, its consequent is one literal, it contains no disjunction, contradiction or existential quantifier, and every consequent variable occurs in an antecedent. The hypothesis must be a ground literal; both `proof_label` and `world_assump_label` must be non-null. Bound the input to at most 8 fact/rule blocks, 16 distinct signed atom patterns and 20 AST nodes across premises and hypothesis. Threshold counts use `proof_label`; cross-tabulate `world_assump_label`. Compute rule/fact/query sizes, proof-list support, duplicate counts, parser failures and bounded operation counts. Save aggregates and hashes only; no text, formulas, row IDs, predictions, model fits or threshold tuning.
- **D:** `SCOPE_PASS` only if at least 10,000 train rows satisfy the fragment, each `proof_label` has ≥1,000 rows, the independent verifier exactly matches candidate and label aggregates, tree-fingerprint aggregate, and parser-failure counts, and no inconsistent source-field alignment is found. Otherwise record `SCOPE_FAIL`/`UNCERTAIN`; do not open validation or test.
- **C:** FLDx2 is synthetic and template-generated; formal-field coverage is not natural-language parsing quality. A bounded Horn subset may disproportionately retain simple rules and omit the diverse theorem cases that motivated the corpus. Train-only counts cannot establish generalization or neural-comparator adequacy.
- **U:** No H1/H2/H3 result, proof-search accuracy, semantic parsing, runtime or efficiency claim. This audit only selects whether to invest in a new held-out protocol.

## Source grammar and rights

- Primary paper: Morishita et al. (2024), NeurIPS 2024, §3 and Appendix D.1–D.4; [proceedings PDF](https://proceedings.neurips.cc/paper_files/paper/2024/file/8678da90126aa58326b2fc0254b33a8c-Paper-Conference.pdf), [arXiv:2411.12498](https://arxiv.org/abs/2411.12498).
- Author grammar reference: `hitachi-nlp/FLD-generator`, branch `NeurIPS_2024`, commit `f17473b4c0dfa3bbbcf613bb87bc8e9719607ddc`, especially `FLD_generator/formula.py` and `FLD_generator/formula_checkers/z3_logic_checkers/intermediates.py`. The generator repository is Apache-2.0; it is reference material, not copied data.
- Data: author release `hitachi-nlp/FLDx2` revision `4ed4bc0dac57ebe4b34020070f29f8105d672e57`, train shard only, CC BY 4.0 corpus terms documented by the linked `FLD-corpus` source as audited in R58.

## Reproducibility and next decision

Commit the R60 profiler and an independently implemented verifier before running this audit. The verifier must independently classify every candidate record and recompute aggregates from the same hash-pinned train shard. Preserve all failed attempts in separate directories. If `SCOPE_PASS`, preregister a validation-only H3 comparator-adequacy screen and separate classical proof-engine plan before validation access. If the scope gate fails, park this task/fragment and select another licensed candidate without reopening R59's gate. Official validation/test remain closed for R60.

## Pre-run syntax-scope amendment (2026-12-05)

After the initial R60 plan was committed at `a10e68f`, one train-only formula row was inspected to assess parser grammar feasibility. That inspection showed premise forms containing conjunctions beyond the initial ground-atom-only allowance. Before any R60 aggregate counts or parser run, the premise grammar was widened to permit ground conjunctions of signed literals and universally quantified literal/conjunction facts, in addition to universally quantified Horn implications. Disjunction, existential quantification, unsafe rule variables, and nonliteral conclusions remain excluded. The 10,000-row overall threshold, 1,000-per-label threshold, independent aggregate-agreement criterion, input bounds, and train-only boundary are unchanged. The inspected row's text, formulas, and ID were not retained in research artifacts. This amendment is a transparent scope correction, not evidence about coverage or outcomes.
