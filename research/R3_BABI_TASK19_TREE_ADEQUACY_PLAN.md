# bAbI Task 19 non-neural comparator adequacy screen

Status: preregistered before implementation and fitting (2026-12-04). This is a train-only development screen for whether a conventional small tree/forest baseline can serve as a competent comparator. It is not confirmatory H3. The official validation and test split members are not extracted or scored.

## Motivation and prior evidence

The licensed bAbI Task 19 v1.2 source archive is preserved with Facebook, Inc. CC BY 3.0 attribution. Its training set has 9,000 examples with a fixed two-direction output; the existing parser creates directed graph facts and source/target queries. BFS and marker propagation reached 100% exact direction sequence on the separate validation split. The fixed sparse bag-feature MLP adequacy screen averaged only 36.7% validation accuracy; a bounded width/iteration diagnostic reached 45.6%, so that MLP family is parked. See [feasibility plan](R3_BABI_TASK19_FEASIBILITY_PLAN.md), [MLP adequacy plan](R3_BABI_TASK19_MLP_ADEQUACY_PLAN.md), and [MLP result](../results/babi_task19_mlp_adequacy_20261204_r3/README.md).

A separate training-only grouped cross-validation screen can assess whether simple non-attention classifiers over the same parsed fact/query tokens provide an adequate comparison. Grouping by story prevents questions from the same graph/story crossing folds. This is a baseline-adequacy decision, not a test of learned text extraction or representational transfer.

## H/T/D/C/U

- **H:** At least one frozen conventional tree/forest candidate trained on the sparse parsed-fact/query feature map reaches mean ≥95% exact two-direction accuracy under five-fold story-grouped OOF evaluation on the 9,000 official training examples.
- **T:** Extract only `qa19_train.txt` from the pinned archive; do not extract/read/hash/count `qa19_valid.txt` or `qa19_test.txt`. Use the existing deterministic parser and binary feature map (`edge:subject:direction:object`, `source:name`, `target:name`). Target is the exact direction sequence string. Make five deterministic `GroupKFold` folds by `story_id`; fit a fresh `DictVectorizer` on each fold's training rows only. Candidates (all single-process CPU, one thread): `DecisionTreeClassifier(max_depth=16)`; `DecisionTreeClassifier(max_depth=None)`; `ExtraTreesClassifier(n_estimators=256,max_features="sqrt",min_samples_leaf=1)`; `RandomForestClassifier(n_estimators=256,max_features="sqrt",min_samples_leaf=1)`. Use seeds `{11,22,33}` for stochastic candidates. Save all fold/seed OOF predictions and metrics, class/fold coverage, fit and inference time, serialized fold-model bytes, source member hash, environment and checksums. The small tree is deterministic but retains one OOF record per fold.
- **D:** Comparator adequacy PASS only if the best candidate's mean exact OOF accuracy across all 3 seeds and 5 folds is ≥95%; otherwise FAIL and do not open official validation/test under this candidate. Report story-cluster bootstrap 95% intervals across OOF predictions and per-fold metrics; do not alter the 95% gate after fitting. No architecture-speed criterion applies at this screen.
- **C:** Candidate selection uses the same 9,000 training examples with grouped OOF folds and can overfit the finite training-generating distribution; the feature map exposes graph-edge identity but is not raw-text learning. Tree/forest implementations are conventional CPU baselines and have different model/storage structure from the MLP.
- **U:** One synthetic-style generated task and one fixed train partition; no untouched external corpus, no new-vocabulary test, no modern teacher, no H1/H2, no confirmatory H3, no energy, no full FAUSTUS/KODIAK semantics, and no historical-causation test. A PASS only justifies separately preregistering a later H3 protocol; it does not establish tree/forest superiority.

## Reproducibility and exclusions

Freeze code and plan in a clean commit before training; write to a new result directory and never overwrite failed runs. Use the source tarball SHA-256 and train-member SHA-256. The runner must access only the train member; test/validation members remain unopened. Save fold IDs, group IDs, all OOF predictions, warnings, model files/bytes, environment, timings and checksums. Do not use external paid APIs or compute. Test data must remain closed.

## Frozen implementation binding before fitting (2026-12-04)

Runner and independent verifier are frozen at code commit `050acd286b66b72ba4b7f391e17e73c43548621d`. Run directory: `results/babi_task19_tree_adequacy_20261204_r1/`. Execute only from a clean detached checkout at the exact commit. The test and official validation members remain unopened; all outputs are OOF predictions within the train member. No fit metrics have been inspected.

## First invocation failure amendment (2026-12-04)

The frozen runner successfully fit and serialized the two decision-tree candidates (10 fold models), then raised `KeyError: 'candidate'` while collecting candidate summaries because the prior candidate-summary record does not contain that key. It emitted no OOF prediction file, no adequacy score, and no verifier input. Only the training member had been extracted. Preserve the partial model files and failure record at r1 as **NOT_RUN / IMPLEMENTATION_ERROR**; do not infer any model accuracy. Patch the summary filter with a key-safe predicate and run the corrected implementation under a new frozen source commit and output directory `results/babi_task19_tree_adequacy_20261204_r2/`. Validation/test members remain unopened.

## Corrected source binding before fitting (2026-12-04)

The implementation filter fix is frozen at `1f3f641473b38f20d09c3afaef6f23fd981330fa`. Run the corrected train-only OOF study at `results/babi_task19_tree_adequacy_20261204_r2/` from a clean detached checkout of this exact commit. r1 remains an immutable implementation-error record; no metrics or predictions from it count toward the registered gate.

## Second invocation resource amendment (2026-12-04)

The corrected r2 runner completed and saved five depth-16 tree models (about 0.21 MB each), five unrestricted tree models (about 1.4 MB each), then five 256-tree ExtraTrees fold models (about 502 MB each). At 2.4 GB of output, execution was interrupted before any OOF predictions, candidate summary, accuracy, or verifier input had been written. These are storage observations only; r2 is **NOT_RUN / RESOURCE_LIMIT**, with no model-quality result. The official validation/test members remained unopened. The partial model file hashes and sizes are recorded in the r2 attempt manifest; bulky, unusable partial models were removed after recording those hashes to avoid committing 2.4 GB of models that have no associated OOF evaluation.

Before a fresh run, resource limits were preregistered based only on those observed artifact sizes, without inspecting accuracy: keep the two decision-tree candidates; bound stochastic forests at 64 estimators and 64 leaves per tree; and write each fold's predictions/metrics immediately as a durable checkpoint. New run path: `results/babi_task19_tree_adequacy_20261204_r3/`. This amendment retains the same 95% adequacy gate, dataset, features, grouped folds, seeds, and train-only split access. It changes the candidate capacity and adds interruption-safe output; it does not convert the screen into H3.

The amended runner is frozen at clean code commit `068c3d4256e893476e82388d1aa00096779c6903`. Run from a detached checkout of this exact commit with a new, empty r3 output directory. The only registered success criterion remains mean five-fold OOF exact accuracy ≥95%; otherwise report comparator inadequacy and keep official validation/test unopened for this candidate.

## r3 outcome

The r3 screen completed and the independent verifier passed with zero failures across 72,000 OOF rows and 40 fold models. Mean pooled exact accuracy was 13.39% for the depth-16 tree, 20.86% for the unrestricted tree (95% story-bootstrap CI 20.02–21.71%), 18.89% for ExtraTrees, and 18.71% for RandomForest. The frozen 95% adequacy criterion **FAILS**. Only the official training member was read; validation/test remain unopened. The result rejects this parsed-edge feature map plus these tree/forest candidate configurations as an adequate comparator on this split. It does not establish an intrinsic tree/forest limit, H1/H2, confirmatory H3, or historical causation. See the complete [r3 archive](../results/babi_task19_tree_adequacy_20261204_r3/README.md).
