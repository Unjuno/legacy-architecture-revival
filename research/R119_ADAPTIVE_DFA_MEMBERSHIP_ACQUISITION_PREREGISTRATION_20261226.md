# R119: active membership acquisition versus random queries

Status: **PREREGISTERED; no R119 task data generated**.

## Question and scope

R118's post-hoc diagnostic found 350/512 tasks with multiple DFA candidates after 24 random membership observations. R119 tests whether classical adaptive query selection can reduce that ambiguity more efficiently than random additional queries. It keeps the grammar, oracle, candidate filter, final selector and total membership-query budget fixed. This is a synthetic information-acquisition experiment, not a language generator, LLM comparison, historical-cause result, or H2/H3 test.

## H/T/D/C/U

- **H:** Starting from the same 12 random membership queries per target, selecting each additional query to split the current consistent-candidate set as evenly as possible increases exact-language recovery by at least 5 percentage points over random extra queries at total budget Q=24, with a paired task-bootstrap 95% CI lower bound above zero in each of three independent 512-task blocks.
- **T:** Freeze implementation/protocol before data. Use the frozen 56,014 minimal canonical four-state DFA grammar and draw 1,536 distinct target structures from it with data seed 1192026; partition the deterministic sample into three blocks of 512. For each target, sample 12 initial word IDs uniformly without replacement from the 511 strings of length 0–8. Both policies receive those exact same queries. The random policy draws a fixed random permutation of the remaining words. The active policy chooses the unused word maximizing `min(n_positive_candidates, n_negative_candidates)` over the current consistent candidate set, ties by smallest word ID; if all remaining words are non-splitting, choose the smallest unused ID. Every answer comes from the fixed DFA teacher. Evaluate nested total query budgets Q=12,16,24,32. At each budget the same fixed lexicographic-first-consistent-DFA selector is used. No trainable model or test rows.
- **D:** Primary endpoint is paired exact-language recovery at Q=24. `SUPPORTS_ACTIVE_ACQUISITION` requires active−random >= +0.05 and paired percentile-bootstrap 95% CI lower bound >0 in all three blocks (10,000 resamples, PCG64 seed 119202612 per block). `FAIL_NO_ACTIVE_GAIN` requires all three block-wise CI upper bounds <=0. Otherwise `UNCERTAIN`. Q=12/16/32, unique-candidate rate, candidate counts, oracle calls, CPU/wall cost, and transitions are descriptive secondary results. No pooling blocks for the primary decision.
- **C:** The finite grammar and query vocabulary may favor exact candidate elimination; active split maximization can overfit this grammar; random query order changes between tasks but is shared across policies only at the initial 12; canonical target sampling is not a natural-task distribution; candidate-set ambiguity is not the only cause of R118 failures.
- **U:** Each block contains 512 distinct target structures and uses paired active/random routes on the same targets. Bootstrap by target within block. Record interpreter, hardware, one-thread backend, grammar/table preprocessing, task-level route time, median/p95, total CPU/RSS and exact query counts. This is one host; no hardware-independent speed claim. Energy and money are not measured.

## Fixed algorithm and accounting

Candidate filtering uses R110's full packed truth-table grammar and is identical in both arms. Active selection maximizes the smaller of the positive and negative candidate counts for each unused word. Both arms ask exactly Q membership queries at each reported budget, including the shared initial 12. The oracle execution, candidate update and final selection are included in task-level route timing. One-time grammar/table construction is reported separately. The target DFA is used only by the oracle and independent metric checker, never by the selector except through query answers.

## Integrity and exclusions

The builder refuses overwrite and binds exact R110, runner and protocol hashes. The independent verifier rebuilds all 1,536 targets, initial query sets, oracle answers, candidate sets, active choices, random query sequences and DFA equivalence without importing the R119 runner. Preserve raw per-task outputs. CPU cap: 1,800 process CPU-s and 1 GiB RSS; preserve partial outputs on cap. No LLM, external model/API, natural-language description, fitted selector, extra training, hidden test, power measurement, or generator is used.
