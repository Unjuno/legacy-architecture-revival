# bAbI Task 19 lightweight MLP comparator adequacy screen

Status: registered before MLP fitting; uses only the licensed `en-valid-10k` train and validation members. The test split remains unopened. This is a development comparator-adequacy screen, not confirmatory H3.

## Rationale and prior feasibility

The source-aligned parser plus BFS and marker propagation reached 100% exact direction-sequence accuracy on all 1,000 validation questions in the preceding feasibility audit. BFS was faster in that implementation. A lightweight learned comparator is still needed before considering a balanced H3 experiment. Training-file-only inspection shows 9,000 training queries with fixed output length two and 12 distinct direction-sequence labels; no validation labels are used to define the label inventory. The original bAbI paper notes the task needs a general search procedure, and its tested LSTM/Memory Network results are weak, making this a useful but challenging model-adequacy check.

## H/T/D/C/U

- **H:** A one-hidden-layer, attention-free MLP trained on the 9,000 Task 19 training examples can reach at least 95% exact direction-sequence accuracy on the validation partition using a sparse feature representation of parsed facts and query endpoints.
- **T:** Reuse the pinned source archive and deterministic parser from the feasibility audit; read only `qa19_train.txt` and `qa19_valid.txt`. Encode each fact as one categorical token `edge:<subject>:<direction>:<object>`, plus `source:<name>` and `target:<name>` query tokens. Use binary bag-of-feature vectors. The target is the exact two-direction gold sequence as a 12-class string label. Fit scikit-learn `MLPClassifier` candidates with one ReLU hidden layer of width `{32,64,128}`, Adam, `alpha=1e-4`, batch size 256, learning rate 1e-3, up to 200 epochs, early stopping (10% train-internal validation, patience 10), and seeds `{11,22,33}`. Select width by highest mean of the three external validation accuracies; ties choose smaller width. No test path is opened or hashed.
- **D:** Comparator adequacy **PASS** if selected-width mean exact validation accuracy is at least 95%; otherwise **FAIL** and any comparative H3 run remains NOT_RUN. Report per-seed validation accuracies, story-cluster bootstrap intervals, convergence warnings, offline fit time, serialized model/parameter/vocabulary bytes, validation full-path latency, peak RSS and input hashes. The 95% gate is not changed after the run. A pass is only sufficient to design a separate H3 protocol; it is not evidence of H3.
- **C:** The data are generated and highly templatic with a fixed six-location vocabulary, fixed five facts, and fixed two-step outputs. The symbolic feature adapter makes graph structure explicit and shares parser cost with classical methods; this is intentionally favorable to a small classifier but does not test raw-language learning. MLP inability may reflect the feature/model family rather than an essential limit of neural models.
- **U:** One Task 19 generator configuration, one training/validation split, no test confirmation, no unseen vocabulary, no learned text extraction, no full FAUSTUS/KODIAK semantics, no H1/H2, and no historical-causation claim.

## Reproducibility

Freeze runner and plan in a clean Git commit before fitting. Save validation predictions (not passage text), train/validation source member hashes, model files, environment, fit/timing/resource summaries and SHA-256 manifest under a new result directory. Attribute Facebook, Inc., bAbI tasks v1.2 under CC BY 3.0 and cite Weston et al. (2015), arXiv:1502.05698. Preserve all failed or nonconverged candidates. Test remains closed.

## Label dtype amendment (2026-12-04)

The first registered invocation loaded train and validation, then failed during the first training candidate because string targets had NumPy `object` dtype and scikit-learn 1.8.0 early-stopping scoring attempted `isnan` on that dtype. It produced no fit metrics or validation predictions; no test member was accessed. Store the same direction-sequence labels as NumPy Unicode strings (`dtype=str`) before fitting. Candidate widths, seeds, optimizer, stopping rules, threshold, selection criterion and data splits are unchanged. Preserve the failed attempt and run the amended code under a fresh commit/output directory.

## Numeric target encoding amendment (2026-12-04)

The Unicode-label retry reproduced the same scikit-learn 1.8.0 `isnan` error inside the early-stopping scorer. It loaded train/validation and emitted no validation predictions or fit metrics; no test member was accessed. Encode the 12 target strings as deterministic integer IDs using the sorted label set from training only, fit the same MLP candidates on those IDs, then map predicted IDs back to the original direction sequences before exact scoring and serialization. This is a label encoding only; widths, seeds, optimizer, stopping rules, adequacy threshold, and selection rule remain fixed. Preserve both failed invocations and run from a fresh commit/output directory.

## Outcome and separate capacity-diagnostic registration (2026-12-04)

The corrected run is archived at [`../results/babi_task19_mlp_adequacy_20261204_r3/README.md`](../results/babi_task19_mlp_adequacy_20261204_r3/README.md). The selected width 128 averaged 36.7% exact validation accuracy (95% story-cluster bootstrap intervals for seeds 11/22/33: 38.2–44.3%, 29.7–35.3%, and 33.4–39.3%). The fixed 95% adequacy condition **FAILS**. This is not evidence of a limit of the classical search mechanisms; confirmatory H3 remains NOT_RUN and the test split remains closed. Because accuracy increases with width but remains far below threshold, a separate validation-only capacity diagnostic may test widths 256/512/1024 and up to 400 iterations with the same feature map and seeds. It is a new diagnostic with no test access and cannot replace or overwrite this failed result. If the expanded comparator remains below 95%, stop this MLP family and move to another candidate rather than repeatedly tuning against the same validation set.
