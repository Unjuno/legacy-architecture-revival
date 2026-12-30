# R63 H3 graph-aware comparator development

Registered after the fixed 128-unit MLP failed its train-only adequacy gate. This is a separate train-only candidate-development study. The R63 H3-v1 confirmation set is retired and must not be used by this study or any later confirmation.

## H, T, D, C, U

- **H:** a small relation-aware, node-permutation-equivariant GNN will generalize to held-out generated graphs better than the failed fixed-position MLP because its message passing follows relation-labelled edges.
- **T:** train and evaluate only on the approved R63-v5 training corpus, using a new fixed 20% train-held-out partition with seed 631021, exactly 50 held-out graph rows in each schema × orientation cell. Fit three seeds and record query/cluster accuracy. No R63 H1 development rows or confirmation rows are read.
- **D:** candidate is adequate for a future H3 comparison only if mean held-out query accuracy is ≥95% and every seed is ≥90%. This is a development gate, not H3 PASS.
- **C:** the task's arbitrary two-hop formal composition may not be learnable by a low-capacity graph network under the fixed training budget; the prior MLP's failure may reflect the task/data rather than its node-order encoding.
- **U:** train-only, same synthetic graph family, development split. It cannot establish held-out confirmation accuracy, efficiency, or a classical advantage. No hyperparameter change after observing this development run; a failed candidate is parked.

## Frozen graph-aware model

Two relation-specific graph-convolution layers with hidden width 16. Node initial features are two binary channels: query-source marker and query-target marker. For each layer, compute ReLU(H W_self + sum_r A_r-transpose H W_r) over the four typed outgoing adjacency matrices; first layer maps 2→16 and second maps 16→16. At the query target node, concatenate its second-layer state with 12 one-hot rule labels (body1/body2/head) and 4 one-hot query-predicate labels. A 32-unit ReLU readout and scalar logit predict TRUE/UNKNOWN. No entity IDs, surface text, pretrained weights or attention are used. This model has an explicit graph inductive bias and is a comparator, not the revived architecture under study.

Fit exactly 100 epochs with binary cross-entropy logits, Adam, learning rate 0.005, weight decay 0, batch size 256, one CPU thread, seeds 11/23/37, deterministic per-seed initialization and shuffle. No early stopping, threshold tuning, or model selection. Fit on the remaining 80% of train rows; assess the 20% held-out rows. If it fails the gate, stop this comparator candidate and do not access any confirmation data.

## Reproducibility and decision

Save train/held-out row membership, per-query development predictions, weights, fit times, warnings, package/device versions, hashes, and an independent replay. All candidate-selection output is explicitly DEVELOPMENT_ONLY; no H3 result is produced. Only if adequate may a new H3 confirmation protocol be written and committed before generating any fresh confirmation data. The final H3 comparator must first pass its own locked adequacy gate and use a new confirmation seed, disjoint entity IDs, and one-time scoring. H3 remains separate from H1 and from historical-causation claims.

## Verification correction 001

Independent replay attempt 001 reproduced the saved held-out model predictions, then stopped on a verifier key error: the runner stores cluster summaries under adequacy_gate.cluster_summary, not within each per_seed query-accuracy object. The verifier is corrected to read the separate cluster-summary field. This correction does not change model fitting, data, membership, or metrics; a fresh replay is required.
