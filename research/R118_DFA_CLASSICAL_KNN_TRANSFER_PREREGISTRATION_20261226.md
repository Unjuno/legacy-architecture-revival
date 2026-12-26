# R118: classical kNN versus learned table priors for DFA candidate selection

Status: **PREREGISTERED; R118 task data not generated**.

## Question

R117 replicated a synthetic table-prediction gain from more diverse training tasks, but the gain did not transfer to exact DFA recovery. R113 already used an 8-neighbor table predictor and showed it was a strong development control. R118 asks whether increasing training diversity makes the MLP candidate ranker better than a fixed, same-information classical kNN ranker on a fresh task split.

This is a bounded synthetic finite-language study. It does not test text-to-structure generation, historical failure causes, or H2/H3. No external model/API, GPU, or private data is used.

## H/T/D/C/U

- **H (R118 primary):** with 8,192 training tasks and the same 24 membership observations per task, MLP table predictions rank the same DFA candidate sets at least 1 percentage point better in exact-language equivalence than 8-neighbor kNN, in each of three seeds, with a paired task-bootstrap 95% CI lower bound above zero. Serving time and full-path cost are reported separately; quality does not imply efficiency.
- **T:** before any R118 data generation, freeze protocol and code. Build a fresh 8,192-task training set and 512-task development set from the frozen R110 56,014-DFA grammar, dataset seed 1182026, first family-covered deterministic sample offset. Every task has 24 membership observations. Fit the same MLP and matched nominal-budget conditions as R117 (N=2,048/320 epochs and N=8,192/80 epochs; 5,120 minibatch updates, 655,360 target presentations) for seeds 17/23/41. Compare A (lexicographic first consistent DFA), C-MLP-low/high and C-kNN-low/high. kNN uses the R113 fixed symmetric-difference distance over observed (word,label) pairs, k=8, catalog-index tie-break, and the same known training tables. Each candidate route filters the same full grammar and ranks by binary cross-entropy on the 487 unobserved words. Save per-task predictions/routes, model artifacts, and full-path timing. No test rows are generated.
- **D:** primary per-seed contrast is C-MLP-high minus C-kNN-high exact-language equivalence. `SUPPORTS_MLP_OVER_KNN` requires point difference >= +0.01 and paired 95% CI lower bound >0 for all three seeds. `FAIL_MLP_NOT_BETTER` requires all three upper bounds <=0. Otherwise `UNCERTAIN`. Independently report table accuracy, MLP-high versus MLP-low, both kNN sizes, A, candidate coverage, fit CPU, model/data bytes, median/p95 route latency, peak RSS and total process CPU. No pooled-seed inference and no claim of test confirmation.
- **C:** kNN distance may not match latent task similarity; model and kNN receive the same observed rows but differ in inductive bias and offline cost; candidate-set ambiguity caps recoverability; finite words stop at length 8; target structures are sampled uniformly from the canonical grammar; hardware/runtime noise affects latency.
- **U:** paired bootstrap over 512 development tasks, 10,000 resamples per seed, PCG64 seed 118202612. Seeds share tasks. Record exact software, one-thread backend, fit times and raw route timings. Do not infer architecture-only speed from a single virtualized CPU. Energy and monetary cost are not measured.

## Fixed systems

- Grammar, observation encoding, candidate filtering, DFA equivalence and target table are fixed from R110.
- MLP is R117's 128/64 ReLU `MLPRegressor`, Adam, alpha 1e-4, batch 128, learning rate 1e-3, no early stopping, same initialization within paired low/high seed.
- kNN is R113's exact symmetric-difference distance between 24-item observation sets, k=8, catalog-index tie-break, arithmetic mean of selected training truth tables, probabilities clipped to [1e-6, 1−1e-6].
- A and all C arms use identical candidate sets. A picks the lowest catalog index; C routes rank only the 487 unobserved words by clipped BCE.
- The true DFA is used only for outcome measurement. The development set is not reused for fitting, hyperparameter selection, or candidate-rule changes.

## Reproduction and integrity

Runner must verify pinned R110 and R113 sources and refuse overwrite. The independent verifier will rebuild the grammar, split, observation tables, candidate sets, neighbor lists, exact-language equivalence and paired intervals without importing the R118 runner. Preserve every failure and raw artifact. CPU-only resource cap: 1,800 process CPU-s and 1 GiB RSS, one BLAS/OpenMP thread. If a cap is reached, preserve partial outputs and report `NOT_RUN_RESOURCE_LIMIT` for unfinished conditions.

## Exclusions

No test split, generated natural-language inputs, pretrained generator, direct structure decoder, energy, or monetary break-even analysis. R118 is a development comparison against a known strong classical baseline, not a new claim about general Structural Hypernetworks.
