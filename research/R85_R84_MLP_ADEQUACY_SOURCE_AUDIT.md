# R85 pre-protocol audit: R84 MLP adequacy failure

**Status: source/aggregate audit only; no R84 dev rows were re-opened, no model was retrained, no threshold was changed, and no R85 data or predictions were generated.** This document identifies what the recorded R84 outcome can and cannot tell us before a replacement study is designed.

## Question

R84's exact marker scored 32,000/32,000 development queries, while MLP seeds 17/29/43 scored 69.256%, 69.166%, and 68.419%. All fell below the preregistered 95% adequacy gate, so confirmation was correctly not generated and H3 was not adjudicated. Was the MLP outcome evidence of an execution-mechanism limit, a representation/input mismatch, inadequate optimization, or an interaction among them?

## Findings from frozen code and archived aggregates

1. **The MLP receives an exact but unstructured adjacency tensor.** `features.py::feature` writes 256 edge-indicator slots, 16 fact indicators, and 16 target indicators into a 288-vector. Node IDs are permuted per theory. The architecture is a 288→128→128→1 dense ReLU MLP, trained with unweighted binary cross-entropy and no explicit permutation-equivariant graph operations. The archived post-gate breakdown reports 82.8–85.4% accuracy on reachable strata and 52.7–56.0% on unreachable negatives. This makes negative-query/graph-structure generalization an obvious diagnostic target, but it does not prove why the model failed.

2. **The synthetic generator includes a strong task prior.** Every graph has a nine-node directed backbone with forward edges; confirmation depths 5–8 are held out. Facts for positive examples include one backbone node plus optional side nodes. Negative examples use only side facts and a backbone target. Node labels are randomly permuted. The marker computes exact closure. The current dense MLP must infer closure and exploit this generative structure from examples; the accuracy gap is therefore not a controlled test of marker-vs-MLP execution alone.

3. **Training fit accuracy is not enough to diagnose optimization.** All three seeds reach 99.997–100% fit accuracy after the frozen 50 epochs. This shows the outputs can be fit on the training sample, but does not show that optimization converged, that the representation is sufficient for unseen graphs, or that a comparable MLP family cannot generalize. The current run contains no training curves, depth-wise loss history, learning-rate schedule comparison, graph-level CV, or alternate architecture ablation. The report and code therefore do not support a definitive cause.

4. **R84 has no mechanism-efficiency result.** No full-path timing, throughput, isolated route RSS comparison, parameter/working-state comparison on confirmation, or depth-5–8 confirmation score exists. Marker exactness on dev is not a speed result. H1, H2, language extraction, and historical failure causation are untouched.

## Hypothesis ledger

- **H (falsifiable):** the R84 neural adequacy failure is not attributable to a demonstrated intrinsic limit of the MLP mechanism; at least one preregistered graph-aware comparator with the same graph/query information can meet ≥95% fresh-development accuracy. This is a new candidate claim, not a rescue of R84.
- **T (minimum test):** before any new data, define and freeze one or more input-equivalent comparators, including (a) a deliberately simple exact closure / graph-algorithm upper bound for validating labels, (b) a small permutation-equivariant message-passing neural model, and optionally (c) a symmetry-augmented dense MLP. Fit on newly generated fit graphs and assess only a newly generated dev split with graph families disjoint by isomorphism. Log per-epoch train/dev loss and accuracy, positive-depth and unreachable-negative strata, seed outcomes, and compute. Existing R84 dev remains closed.
- **D (decision):** adequacy passes only if all preregistered neural seeds meet ≥95% overall dev accuracy, no predeclared key stratum falls below its frozen floor, independent BFS replay agrees on all rows, and the data/code locks verify. Otherwise stop that candidate and record the exact failed gate. Only after passing may a separately gated confirmation compare H3 full-path quality and efficiency; R85 adequacy alone cannot claim H3.
- **C (alternatives):** node-permutation sensitivity, too few graph families, depth distribution shift, negative-label shortcut/confounding, BCE/capacity/optimizer choices, and mismatch between uniform query accuracy and the marker's deterministic closure may explain some or all of the gap. Conversely, a graph-aware model could still fail fresh graph generalization despite fitting training data.
- **U (uncertainty):** high. Available data establish the adequacy-gate outcome and descriptive error strata only. The original causal explanation is not identified, and no historical failure cause is established.

## Design consequences

Do not use the opened R84 dev split to select features, architectures, thresholds, epochs, or training schedules. A follow-on must be a new preregistered study with fresh fit/dev data. To isolate mechanisms, hold the graph/query information and output contract constant across comparators, document symmetry treatment and full-path boundaries before data generation, and keep the exact closure implementation as an oracle/upper-bound diagnostic rather than an eligible learned baseline. Report each hypothesis independently: an improved neural comparator would address adequacy, not H1/H2/H3; a later marker speed/quality win would require its own confirmation; none would by itself establish why historical systems failed.

## Provenance

R84 protocol: [R84 plan](R84_MULTISTEP_MARKER_H3_PLAN.md). Frozen implementation: [`features.py`](../experiments/r84_marker_reachability/features.py), [`train_mlp.py`](../experiments/r84_marker_reachability/train_mlp.py), [`generate_data.py`](../experiments/r84_marker_reachability/generate_data.py). Data, seeds, predictions, fit metrics, descriptive strata, and audit evidence: [R84 result archive](../results/r84_fit_dev_20261207_r1/README.md). This source review uses those artifacts but does not re-score their outcomes.
