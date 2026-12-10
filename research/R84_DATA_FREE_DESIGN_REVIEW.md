# R84 data-free design review

Reviewed 2026-12-07 before any R84 code, data, labels, model outputs, or timing were created. This is an author-side structural review, not an independent external or human review. An independent data/oracle/prediction verifier remains a hard execution gate.

## Scope check

- R84 is explicitly H3 only: structured implication graphs are the same input to marker propagation and the neural model. It does not claim representation transfer, H1, H2, FAUSTUS source fidelity, or historical causation.
- The LogicInference paper motivates proof-chain and depth-held-out task structure. The external dataset and generator are not used. R84 records all theory/query content as project-authored CC0-1.0.
- The prior R3 mechanics scaffold is not reused; R3's parser-A ceiling and different positive-Horn grammar are recorded as prior-art limits.

## Structural review and corrections

The first R84 draft described one fixed fact set per theory while requesting 256 unique queries over 16 targets. That input schema could not support the declared query density. Before freezing, it was corrected to a query-specific fact set plus target, keeping the 288-dimensional MLP input (256 adjacency bits + 16 fact bits + 16 target bits). The marker route computes transitive closure once per theory and reuses it across queries; the neural route receives the same graph, query facts, and target.

The graph construction now explicitly guarantees each proof-depth stratum: a 9-node directed backbone supplies shortest paths 1–8, while seven side nodes never reach the backbone and provide enough distinct positive fact-set combinations and negative queries. Reverse edges are adjacent-only, so they create cycles without shortening backbone distances. Side cycles and backbone-to-side edges add distractors, branching, and convergence. A per-query independent reachability check still validates every label.

Fit/development and confirmation are separated by positive shortest-path depth (1–4 versus 5–8). This is a deliberately narrow out-of-depth test, not broad distributional generalization. Random node-ID permutation is required so the MLP cannot read layer or proof depth from fixed proposition IDs. The independent verifier must check that property.

The MLP has a fixed architecture, optimizer, training schedule, three seeds, and 0.5 decision threshold; there is no validation-based tuning. Each model seed must meet the frozen development adequacy gate. If it fails, confirmation stays unopened and H3 is `NOT_RUN_INADEQUATE_BASELINE`.

## Remaining limits before implementation

1. The graph family remains highly structured and has only 16 nodes. Any result is limited to this generated reachability workload and its Python/NumPy CPU backend.
2. The MLP may fail depth generalization after passing development. This is a valid negative screen for that comparator setup, not proof of a classical advantage.
3. The generator, independent BFS verifier, duplicate/isomorphism audit, and NumPy inference replay must be implemented separately and committed before data generation. Any label, split, output, or route mismatch invalidates the candidate.
4. The fixed cross-seed graph family must be checked for exact input duplicates and isomorphism groups before splitting; if grouping changes the registered counts, preserve the failure and amend the plan before generating any fit rows.
5. At inference, exclude PyTorch from the timed MLP path; train offline with the frozen PyTorch setup and serve from exported NumPy weights. If exact score replay differs from the training implementation, stop before timing.

## Implementation review update (2026-12-07)

Data-free implementation drafts now exist under [experiments/r84_marker_reachability](../experiments/r84_marker_reachability/README.md). Python compilation, CLI help, and tiny marker/feature/threshold fixtures pass; these are mechanics checks only, not data, model, or performance results. No R84 data, model outputs, or timing records have been created.

The initial fork-based timing draft was superseded after confirming that child `ru_maxrss` inherits the parent's high-water mark. The current measurement draft uses development-only warm-up followed by fresh exec workers; after request completion, the parent reads `/proc/<pid>/status` `VmHWM` while the worker waits, then cross-checks the worker's `ru_maxrss`. A synthetic three-model-seed harness passed with 1,032–1,464 KiB discrepancy under the preregistered 2,048 KiB tolerance. Training/export, NumPy serving, and fresh-process prediction replay also passed on a tiny synthetic fixture. That fixture exposed and fixed a query-order mismatch between the dev runner and independent verifier. A static import check confirms the timed route and serving modules do not import Torch or the training module. These are mechanics checks only. Amendment 002 documents the measurement method. The installed Torch 2.6.0+cpu is registered under amendment 003 because no 2.10 package was present locally; no R84 data or evaluated model has been generated. Package inventory and module entrypoint hashes are recorded. The full data/oracle/statistics audit and complete code lock remain required before data generation.

The protocol remains **PREREGISTERED, NOT_RUN**. No data generation is authorized by these draft implementation checks.
