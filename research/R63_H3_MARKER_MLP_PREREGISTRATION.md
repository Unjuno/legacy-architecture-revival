# R63 H3: typed marker passing versus a small MLP

Registered before generating the confirmation corpus or fitting the H3 comparator. Scope is only a controlled structured-graph benchmark; H1's development set remains closed to H3 model selection. The overall Legacy Architecture Revival goal remains active.

## Question and claims

**H3:** given the same stipulated R63 graph, one rule, and structured query, does classical relation-typed marker passing retain answer accuracy within 1 percentage point of a competent small MLP and deliver at least a 2× full-path latency advantage? This tests a narrow graph-composition task, not natural-language extraction or historical failure causes. H1 has been independently adjudicated FAIL for the frozen MiniLM readout; H3 is an independent oracle-structure comparison and does not revise H1.

## Data and split

- Fit source: only the approved R63-v5 train corpus (`results/r63_train_feasibility_20261205_r5/train.jsonl`, SHA-256 `056f0981de9c74792155abf47020761015b8acf2e9109a97c41c697adfcbd777`). Use its 12,000 graph rows and paired 24,000 TRUE/UNKNOWN query examples.
- MLP adequacy split: deterministically hold out 20% of train clusters within each schema × path-orientation cell using Python `random.Random(631011)`; no development H1 rows or outcomes are used. Fit only the remaining 80% for the adequacy gate. This is a fixed capacity gate, not hyperparameter selection.
- Confirmation: generate exactly 4,800 fresh clusters using seed `6310`, 100 clusters in every 24-schema × 2-orientation cell, with fact/rule/query template lineages 12–15. Write no other confirmation data. These lineages have not been used in R63 train or H1 development. Entity IDs must be disjoint from train and H1 development. Paired query labels: 4,800 TRUE and 4,800 UNKNOWN. The same independently audited renderer and closure semantics are used.
- The MLP and marker receive only the JSON structured facts, rule, and query fields. They do not receive sentence text or call an encoder. Entity IDs are mapped to indices by sorted exact ID within each graph; the MLP input uses a 14-node bound already fixed by the generator.

## Systems

1. **M — typed marker passing.** Build relation-indexed outgoing adjacency from the eight observed facts. For each query `(head,s,t)`, start a marker at `s`, propagate along rule body1 to each intermediate node and body2 to its outgoing targets, and answer whether `t` is reached as a head-relation result. This is the fixed two-step classical mechanism; no learned weights or search over unrelated rule schemas.
2. **N — small neural baseline.** One `sklearn.neural_network.MLPClassifier`: 828 input features → one 128-unit ReLU hidden layer → one binary output. Input is the 4×14×14 binary relation adjacency tensor flattened (784), one-hot rule body1/body2/head (12), query predicate (4), query source (14), and query target (14). Fixed `solver=adam`, `alpha=0`, `batch_size=256`, `learning_rate_init=0.001`, `max_iter=100`, `tol=0`, `early_stopping=False`, `shuffle=True`; seeds 11, 23, 37. No text features, pretraining, tuning, or post-fit calibration.

The MLP adequacy gate passes only if the 20% train-held-out query accuracy is at least 95% mean and at least 90% for each seed. If not, report `H3=NOT_RUN` for an inadequate comparator; do not change architecture or fit settings after looking at confirmation.

## Metrics and decision

- Primary: exact TRUE/UNKNOWN query answer. Report each seed, equal-weight seed mean, marker result, and 10,000 paired graph-cluster bootstrap 95% percentile CI for `M accuracy − N accuracy`, RNG seed `631012`.
- **H3 PASS** requires: marker exact accuracy 100%; MLP adequacy gate passes; lower CI for `M−N` is greater than −1.0 pp; complete-path median latency ratio `N/M` is at least 2.0× and its paired cluster bootstrap 95% lower bound is greater than 2.0×; and marker peak RSS/model bytes are no greater than the MLP route.
- **H3 FAIL** if the MLP is adequate and marker fails the noninferiority margin or the speed ratio is below 2×. If confidence intervals overlap a decision boundary, report `UNCERTAIN`. If the MLP adequacy gate fails, report `NOT_RUN` for comparative H3.
- No threshold may be altered after confirmation generation or scoring. Keep accuracy, speed, model bytes and peak memory separate. Energy is `NOT_MEASURED` without a physical meter.

## Runtime boundary

Measure the complete structured-input path from one raw JSONL graph row: JSON deserialization, node mapping, relation-graph construction/features, rule/query handling, inference/marker propagation, and answer decode. One cluster (two paired queries) is batch size one. Models are loaded before serving timing; record load/fit costs separately. Measure first 200 confirmation clusters in file order with seven paired passes; randomize method/seed order per pass. Report p50/p95 cluster latency, throughput, raw pass durations, CPU model/governor if available, software versions, numeric precision, and isolated serving-worker peak RSS. Use CPU only and one thread per worker. Do not claim device-independent speed or include offline training as serving latency; report offline fit cost separately.

## Audit and limitations

An independent verifier must check all rendered text/structured fields, template-lineage boundaries, entity disjointness, factorial counts, query labels by recomputing closure, all raw predictions, stored metric aggregates, and H3 decision. Save generator/runner/verifier source hashes, data/model hashes, environment, seeds, raw rows/predictions, timing samples and checksums. Preserve failed attempts immutably. One primary semantic review is available; no independent human agreement. The cross-relation composition axioms are stipulated and unusual; this is a generated, pre-structured task with 14 anonymous entities and eight facts, not open-domain reasoning. It cannot prove why historical systems underperformed or establish a general efficiency advantage.

## Reproduction

Exact commands will be added to the immutable result report after generation and run. No confirmation data or outcomes exist at registration time.

## Clarification 003 (2026-12-05, before model fit)

For the MLP runtime path, relation adjacency and rule one-hots are constructed once per cluster and reused for its paired queries; query-specific predicate/source/target one-hots are then appended. The seven pass method/seed order is independently shuffled for each pass by random.Random(631013 + pass_index). These details make the complete-path timing reproducible. No model has been fit and no confirmation prediction exists at this point.

## Clarification 001 (2026-12-05, before model fit)

The 20% train-held-out adequacy gate is implemented by grouping train-row indices by `(schema_id, path_orientation)`, sorting the 48 keys, seeding one `random.Random(631011)`, shuffling each cell's ascending row-index list in sorted-key order, and taking exactly the first 50 indices per cell as held out. The remaining 200 per cell fit the gate models. This makes the gate split exact and reproducible; no confirmation outputs had been produced. The already generated confirmation corpus passed the independent row/render/template/closure/entity-disjointness audit (4,800 rows; 4,800 TRUE/4,800 UNKNOWN; 0 errors). Its data and report are immutable; this clarification changes neither data nor model settings.

## Clarification 002 (2026-12-05, before model fit)

Feature vector indices are fixed as follows: adjacency flattened in NumPy C order with relation index order `contains, precedes, assigned_to, derived_from` and sorted entity index for both node axes; then three consecutive 4-value rule one-hots (`body1`, `body2`, `head`); then 4-value query-predicate one-hot; then 14-value query-source one-hot; then 14-value query-target one-hot. Values are float32. Each training row contributes query vectors in the stored `row['queries']` order. The MLP uses only these vectors and boolean answer labels. No H1 development rows, text fields, or H1 outcomes enter the H3 fit or adequacy split.

## Analysis correction 001 (2026-12-05, before corrected independent replay)

H3 run 001's preregistered train-held-out MLP adequacy gate did not pass: mean query accuracy 48.50%, with seed scores 48.23%, 49.17%, and 48.10%, below the registered 95% mean / 90% per-seed floors. The runner produced no confirmation predictions or serving timings and records `NOT_RUN_INADEQUATE_MLP`. Independent verifier attempt 001 reproduced the gate values but incorrectly treated an expected inadequate-comparator outcome as an error. The failure record is saved in the run archive. The correction removes that erroneous verifier condition only; it does not change the model, split, gate, or outcome. Corrected replay attempt 002 must independently verify the `NOT_RUN` disposition.

## Process note 001 (2026-12-05)

The frozen run-001 runner materialized the confirmation feature matrix and answer-label array in memory before completing the train-only adequacy gate. Those confirmation values were not passed to fitting, used in the gate calculation, scored, or written to predictions; nevertheless the confirmation corpus is now considered accessed and will not be reused for any future H3 confirmation. Future variants must complete the train-only comparator gate before reading confirmation rows or labels. The run archive retains the source and this process deviation; the MLP gate itself used only the registered train-derived partition.
