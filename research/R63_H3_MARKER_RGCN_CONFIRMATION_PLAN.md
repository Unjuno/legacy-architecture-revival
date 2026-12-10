# R63 H3 confirmation: typed marker passing versus small R-GCN

Registered before generating confirmation-v2 data or fitting final models. This is a fresh H3 attempt after H3-v1 was correctly classified NOT_RUN for an inadequate MLP. H3-v1 seed-6310 confirmation is retired and must never be scored by this protocol.

## H, T, D, C, U

- **H:** on fresh structured R63 graphs, typed two-step marker passing will match the adequate 2-layer relation GNN within 1 percentage point and deliver at least 2× complete-path speed.
- **T:** fit on approved R63-v5 train rows; pass a new 20% train-held-out adequacy gate; only then read and score exactly 4,800 fresh confirmation clusters with seed 6312 and relation/rule/query template lineages 12–15. Confirmation labels are paired TRUE/UNKNOWN. Every graph has fresh entity IDs disjoint from train, H1 dev, and retired H3-v1 data.
- **D:** adequate comparator requires at least 95% mean and 90% per seed on the locked train-held-out split. H3 PASS requires marker accuracy=100%, lower paired cluster-bootstrap 95% bound for marker−R-GCN greater than −1 pp, median full-path latency ratio R-GCN/marker at least 2× with lower paired 95% bound greater than 2×, and marker peak RSS/code bytes no greater than the neural route. H3 FAIL if a confidence interval is wholly beyond a registered failure boundary or a deterministic requirement fails; otherwise UNCERTAIN. Failed adequacy is NOT_RUN, not H3 FAIL.
- **C:** the GNN may remain slow despite being accurate; marker passing may lose accuracy on fresh graph structures; the stipulated cross-relation axioms may favor memorization or graph-specific behavior.
- **U:** one synthetic pre-structured task on one CPU host; same rule schemas and graph generator family; no NL extraction, broad OOD, or historical causation. CPU model/governor may be unavailable; do not generalize speed to other hardware.

## Frozen systems

**M — classical typed marker passing.** Index the eight input facts by relation and source. For each query (head, source, target), place a marker at source, propagate over body1 edges and then body2 edges, and test whether target is reached under the head predicate. No learned parameters.

**N — relation-aware GNN.** Use the candidate that passed the separately registered train-only development gate: two typed message-passing layers of width 16; source/target node markers; each layer computes ReLU of the self transform plus the sum over four relation-specific transforms of incoming source-node states; gather the target node after layer 2; concatenate the 12 rule one-hots and 4 query-predicate one-hots; 32-unit ReLU readout and scalar logit. Exactly 100 epochs, Adam lr=0.005, zero weight decay, batch size 256, one CPU thread; seeds 11/23/37. No text, entity-ID features, pretrained weights, attention, early stopping or retuning. Fit only after the train-held-out adequacy gate is computed.

Adequacy split: group train rows by schema_id and path_orientation, sort 48 keys, seed random.Random(631022), shuffle each ascending row-index list, hold out exactly 50 per cell. The runner must finish this gate before it reads confirmation bytes or labels. If the gate fails, write no confirmation prediction and preserve the set as unscored.

## Evaluation and runtime

Primary outcome is exact TRUE/UNKNOWN query answer over 4,800 clusters / 9,600 queries. Report each seed and equal-weight seed mean. Compute 10,000 paired graph-cluster bootstrap resamples for marker−R-GCN accuracy (seed 631025). Confirmation scoring is once only.

For full path timing, measure raw structured JSONL row parse, node mapping, relation graph/index construction or tensor feature construction, model/marker computation, and answer decode. One cluster with its two paired queries is batch size one. First 200 confirmation rows in file order, seven passes, randomized method/seed order per pass using seed 631023. Fresh subprocess per method/seed; model loading is before timing, and isolated worker peak RSS is recorded. CPU only, one thread. Bootstrap the paired per-cluster median latency ratio using 10,000 resamples, seed 631024. Report fit and model-loading costs separately. Energy is NOT_MEASURED.

## Integrity and claim boundary

Use the train-only gate as a strict access boundary: no confirmation file open, parse, feature construction, or label read until all three gate models pass. Independently audit the generated split, entity disjointness, exact rendering, template lineage, all one-step labels, gate predictions, final model predictions, aggregate metrics, decision, and timing records. Preserve every failed attempt. The graph-aware development result is candidate selection only and must not be pooled with this confirmation. H3 cannot establish natural-language extraction or historical failure causes; overall goal remains ACTIVE.

## Clarification 001 (2026-12-05, before confirmation generation)

For the resource criterion, “model bytes” means learned runtime weights and required per-method data assets; common source code is reported separately, not counted as model capacity. Marker passing has zero learned model bytes; the R-GCN state dictionary bytes are reported. H3 PASS requires marker isolated-worker peak RSS no greater than the R-GCN worker and zero marker learned bytes. The runner must compute the train-only adequacy gate before opening, hashing, parsing, or encoding any confirmation bytes; an inadequate gate writes only a NOT_RUN report.
