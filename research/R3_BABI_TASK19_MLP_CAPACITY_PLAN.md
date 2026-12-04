# bAbI Task 19 MLP capacity diagnostic

Status: registered on 2026-12-04 after the separate width-32/64/128 adequacy screen failed. This is a development diagnostic on the same train/validation split, not confirmatory H3. The earlier FAIL archive remains immutable; no test member may be read, hashed, counted, or evaluated.

## H/T/D/C/U

- **H:** The observed low score is primarily a capacity/optimization limitation of the registered shallow sparse-feature MLP settings; increasing width and iteration budget will raise mean validation exact match to at least 95%.
- **T:** Reuse only the licensed bAbI v1.2 `qa19_train.txt` and `qa19_valid.txt` members and the frozen deterministic parser/feature map from `experiments/babi_task19/mlp_adequacy.py`. Fit one-hidden-layer ReLU sklearn MLPs at widths `{256,512,1024}`, seeds `{11,22,33}`, and `max_iter=400`, retaining the registered Adam, alpha, batch size, learning rate, train-internal early stopping, sparse binary edge/query features, and exact direction-sequence labels. Select the width by highest mean external validation exact accuracy; ties choose smaller width. Save all candidates, per-query validation outputs, resources and digests in a fresh result directory. Report both fit and inference costs; no test access. The pre-run hypothesis, candidate family, stopping rule and limits are committed before execution.
- **D:** Capacity alternative is supported only if the selected width reaches at least 95% mean validation exact match across all three seeds. Otherwise it fails and this feature-map + one-hidden-layer MLP family is parked; no further width search on this validation set. Either result leaves H3 NOT_RUN. A pass only permits preregistering a new confirmatory comparison and does not permit treating validation as test.
- **C:** Same-split adaptation may overfit validation model selection; early stopping uses an internal subset of train, but widths are chosen using validation. Poor performance could reflect the bag features' inability to encode ordered traversal, not width. Increasing width can also worsen fit time, model storage and inference resources; this diagnostic is not an efficiency comparison.
- **U:** Single generated Task 19 configuration and split; structured input is supplied by a deterministic parser; no raw-language extraction, OOD entities/topology, test confirmation, learned representation comparison, full FAUSTUS/KODIAK semantics, H1/H2, H3, or historical-causation evidence. The 95% gate is inherited and remains fixed.

## Reproduction boundary

Use a distinct runner/output name and a clean preregistered commit. Preserve all candidates and hashes, including failed attempts. The source archive is attributed to Facebook, Inc., bAbI v1.2, CC BY 3.0; Weston et al. (2015), arXiv:1502.05698. No network service or paid model is needed.

## Outcome (2026-12-04)

The registered run is archived at [`../results/babi_task19_mlp_capacity_20261204_r1/README.md`](../results/babi_task19_mlp_capacity_20261204_r1/README.md). The best selected width 1024 averaged 45.6% exact validation accuracy (seed accuracies 45.2%, 45.8%, 45.9%), far below 95%. Therefore the capacity hypothesis fails under its registered rule and this feature-map + one-hidden-layer MLP family is parked on this split. The screen still does not test H3 and test remains unopened. Do not continue width tuning on this validation set.
