# R27 non-attention MLP comparator screen r3

Status: **INDEPENDENT OUTPUT AUDIT PASS; H3 UNCERTAIN / NOT DECIDED**. Only the pinned official training CSV was read. Official validation, IID/compositional/length test and graph dump remain unopened.

## Scope and deviation

Same three query-group folds and 65,536-dimensional hashed word unigram/bigram features as lexical r2; output is value-stripped AST skeleton classification. The MLP was reduced to one 64-unit hidden layer and max 40 epochs for this CPU-bounded screen. This deviates from the frozen width-256 H3 comparison plan, and all seeds emitted `ConvergenceWarning` at the iteration limit. Therefore the run is a low-budget comparator diagnostic, not a registered H3 decision. Entity values, query execution, energy, full-path latency and process-isolated memory are not included.

## Results

| Seed | Lexical linear micro / macro | MLP-64 micro / macro | MLP fit (s) |
|---:|---:|---:|---:|
| 17 | 72.37 / 72.06% | 69.13 / 69.15% | 34.99 |
| 23 | 72.98 / 73.23% | 69.21 / 69.62% | 35.04 |
| 29 | 73.13 / 72.67% | 64.42 / 64.16% | 34.75 |

Each fold contains 400 supported labels and 955–964 validation rows. The MLP scores below the lexical linear comparator in this undertrained configuration. Do not interpret this as evidence that a classical mechanism is superior: the MLP is smaller than planned, failed to converge, and the best baseline here is already a non-neural linear classifier.

## Independent audit and artifact boundary

`scripts/verify_r27_parser_screen.py` independently recomputes the folds and prediction hash accuracies. It reports zero exact-query group overlap, repeated-NL overlap, unsupported validation classes, and target hash mismatch in each seed. The saved folds contain official row IDs as a documented r2 protocol deviation; no raw NL/query text is stored. This run inherits that deviation.

The runner recorded matrix-only classifier inference, not complete tokenization → hashing → prediction → rendering cost; do not use those values for an end-to-end speed claim. Manifest gives source, environment, code hashes and access boundary. `SHA256SUMS` records archive file hashes.

## H/T/D/C/U disposition

- **H:** The width-64 MLP as configured trails the hashed linear classifier on these grouped train-only folds.
- **T:** Three fixed seeds; same hashed word unigram/bigram inputs; independent row-level output audit.
- **D:** H3 requires adequate comparator training, a same-condition quality bound, ≥2× complete-path speed and memory/size measurements. Nonconvergence and reduced width invalidate a final H3 decision: **UNCERTAIN / NOT_DECIDED**.
- **C:** This could be an underpowered/undertrained MLP, hashed-feature collisions, sparse optimizer advantage, or label support effects. The comparison does not isolate abstract WFA mechanism from linear classification.
- **U:** Only within-label AST-skeleton prediction on already-inspected train data; no official test, entity grounding, graph execution, full path, fresh-process RSS or energy.

H1 and H2 remain NOT_RUN. This experiment is not a project conclusion.
