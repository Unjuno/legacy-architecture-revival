# R27 train-only parser feasibility screen

Status: **protocol draft to freeze before model fitting**. This is an IID-style, within-train exploratory screen on the published training member; it is not confirmatory evidence and does not authorize opening any test member. The task is raw natural-language (`nl`) to a value-stripped, schema-preserving Cypher AST skeleton. It does **not** predict entity values, execute queries, or establish application-level semantic parsing. H1 uses teacher-generated contextual features for both train and held-out inputs and is therefore a representation-quality diagnostic, not an attention-free deployment path; H2 alone evaluates the compiled encoder-free path.

## Motivation and preregistration amendment

The preceding mechanics plan called for `template_id`-grouped validation before the full label profile existed. The later train-only audit found that 85 official template IDs each merge multiple schema-distinct AST skeletons. Therefore `template_id` alone is not an adequate output label and the old split prescription is superseded before model fitting. This protocol groups by full value-stripped AST skeleton and exact raw `mr` query group, retaining at least one grounded query group per eligible class in training. Two duplicate `nl` groups are kept indivisible. The official test members remain closed.

## H/T/D/C/U

### H1: representation with fixed mechanism

- **H:** For an unchanged one-state-per-skeleton weighted finite-state classifier/decoder, frozen contextual token features from the pinned DistilBERT checkpoint improve exact skeleton prediction over a deterministic word/character n-gram representation on grouped train-only held-out examples.
- **T:** Fit only on the registered train fold and score the same validation rows, classes, tokenizer-derived label inventory, fixed WFA topology, decoding/tie-breaking and output renderer. Compare (A) n-gram lexical features with a linear one-vs-rest score table and (B) frozen DistilBERT `[CLS]` representation with the same linear score table. B's transformer is an offline representation builder for H1; its cost is not omitted from reporting. Run seeds 17, 23, 29; report row micro and eligible-class macro exact skeleton accuracy with query-group bootstrap intervals.
- **D:** H1 screen pass only if mean B−A is at least +3.0 percentage points and the 95% query-group bootstrap lower bound is above 0; otherwise FAIL for this representation/task screen. This is a train-only screen, not confirmatory H1.
- **C:** The apparent gain may come from pretrained lexical knowledge, class support or sampling; the fixed linear readout and output mechanism are shared, but feature dimensionality and feature extraction costs differ. A positive result does not prove the historical cause of any past failure.
- **U:** 400 classes are eligible, but some have small support. This split tests within-label variation only, not unseen skeleton composition or entity grounding. DistilBERT pretraining overlap with benchmark text is unknown.

### H2: attention-free compilation/transfer

- **H:** A compact sparse feature-to-skeleton table/student compiled from the same training fold or offline teacher predictions can match an online frozen-DistilBERT linear teacher within 1 pp while reducing complete-path batch-1 median latency by at least 2x and staying within teacher parameter/checkpoint bytes and fresh-process peak RSS.
- **T:** This cycle will first implement the deployment-only sparse student and measure tokenization, hashing, sparse accumulation, WFA decode and renderer end-to-end. Teacher extraction/training/compile time is reported separately as offline cost. No hidden encoder call is permitted in student serving. Use identical raw `nl` validation rows; compare three fixed seeds.
- **D:** H2 screen PASS only if absolute accuracy difference is ≤1 pp (query-group bootstrap CI must not extend below −1 pp), median end-to-end speedup ≥2x, student serialized bytes ≤ teacher parameter bytes and isolated peak RSS ≤ teacher path. Missing any required measurement gives NOT_RUN/NOT_VALIDLY_MEASURED, not PASS.
- **C:** Distillation may fail because the train-only labels do not support the teacher's decision boundary; hashing collisions or CPU implementation may dominate speed. Offline cost may be large and is not amortized without a stated query volume.
- **U:** Current screen is train-only and does not establish generalization to official compositional or length splits. Accuracy noninferiority will be low-powered for rare classes.

### H3: classical mechanism against a simple modern lightweight baseline

- **H:** At comparable train data and tuning budget, the fixed sparse WFA decoder has a better quality/resource tradeoff than a small non-attention MLP on exactly the same lexical input features and output labels.
- **T:** Compare WFA linear score-table decoder with a one-hidden-layer MLP (width 256) on the identical hashed unigram/bigram/character feature matrix, same folds, seeds, and stopping/tuning budget. Measure raw `nl` preprocessing through rendered skeleton output, serialized bytes, fresh-process peak RSS, operations and batch-1 latency on the same pinned CPU/runtime.
- **D:** H3 screen PASS only if WFA is within 1 pp of MLP exact accuracy (query-group bootstrap CI lower bound above −1 pp), at least 2x faster end-to-end, and no larger in serialized bytes and peak RSS. If comparator fails a fixed 50% macro-accuracy adequacy floor, H3 is NOT_RUN.
- **C:** A hashed linear model is itself a very strong non-neural comparator; implementation/backend differences can dominate. A tiny MLP may be underpowered, while a better tuned modern model can reverse the result.
- **U:** This evaluates one finite parser output inventory and lexical featureization, not arbitrary Cypher or graph reasoning. The quality gate may be dominated by entities/query-value variation absent from skeleton labels. The H3 result applies only to the fixed hashed lexical input representation; it is not compared against the contextual H1 teacher.

## Data and fold protocol

Only `data/zograscope_train_v1.csv` from official source commit `b2f91718b1324fdf8c759131d0d7c47c0eb33373` is admissible (1,514,016 bytes; SHA-256 `b889c4b6866d0750b89bde4ef13a20cd920cb7da4ba83262106d43a38c62b77d`; Git blob `f126b8ad663ca81c37547650efad99247a4288ce`). Read CSV with `io.StringIO`, `newline=''`. Do not load any validation/test/length CSV or graph dump. Raw examples must not be committed.

For each seed 17/23/29, within every eligible skeleton class, sort distinct exact raw `mr` groups by SHA256(`seed || raw_mr`) and hold out the first group; train on all remaining groups. Single-query-group labels (44 classes / 102 rows) are training-only and excluded from validation metrics. Keep identical raw `nl` groups indivisible: if any row of a duplicated-NL group is assigned validation, move the whole group to validation; then, for any eligible class left without a training row, move all of that class back to training and exclude it from validation. Report any resulting excluded eligible classes/rows. Freeze the algorithm and archive the resulting row-ID membership hashes before fitting. Canonical target is the parsed AST with only string-literal filter values replaced by `<R27_VALUE_SLOT>`; preserve variable identity, labels, properties, relation sequence, MATCH clause structure, return, order and limit. Decoder emits a label ID and deterministic renderer returns the canonical skeleton.

## Model and measurement requirements

Pin all source/model/code/dependency hashes. The candidate teacher checkpoint is `distilbert/distilbert-base-uncased`; verify the official model card and Apache-2.0 license, exact revision and every used artifact hash before use. The existing environment cache must not be trusted without checking exact hashes. For H1, include teacher tokenization and forward-pass cost on every train/validation input in the end-to-end diagnostic; report the linear/WFA portion separately. Do not describe H1 timing as an H2 deployment result. Fit only a linear readout on training rows; no model sees any held-out or official test text during fine-tuning. Log CPU model, OS, Python, library/backend versions, thread count, clock/power mode if available, batch size, dtype, warmup/repetition policy, and isolated-process RSS instrumentation. Report per-row raw predictions as digests/label IDs, not raw NL. Keep full-path timing separate from encoder-free student timing, and report offline teacher encoding, fitting, distillation and compilation costs separately. No energy claim unless measured.

## Claim boundaries and stop/continue gates

- No official IID, compositional or length test is accessed in this screen.
- No query execution or graph-answer accuracy is claimed; Pole graph provenance remains unresolved.
- H1, H2, and H3 are separate decisions. H1 alone cannot be presented as H2/H3.
- An H1 screen failure rejects this feature/readout candidate, not WFST generally. An H2 failure rejects this compiled student setup. H3 is NOT_RUN if the fixed MLP adequacy gate fails.
- A later blind test may be proposed only after a frozen parser and independent verifier pass and the train-only screen meets predeclared adequacy. No result from this screen alone is a project-level completion result.
