# R107 data-free static resource preflight

Status: **STATIC ESTIMATE ONLY; no graph, labels, random tensors, model, prediction, runtime benchmark, or peak-RSS measurement.** This artifact refines the R107 GNN dimensions into a reproducible arithmetic estimate. It is not a feasibility pass.

## Reproduction

From repository root:

```sh
python scripts/preflight_r107_static_budget.py --output /tmp/r107_static_estimate_replay.json
```

The script reads design constants and a basic host snapshot. It does not import or run PyTorch, create tensors, call a model, or generate R107 input data. On 2026-12-08 it recorded Python 3.12.14, Linux x86_64, AMD EPYC 9V74, 5 CPUs in the container affinity set, 17.6 GiB total and 16.8 GiB available memory at the snapshot. The system has PyTorch installed, but this script did not import or invoke it. Output files are append-only: rerun with a new output path. Compare arithmetic fields; host memory availability varies over time.

## Explicit GNN assumption

For each of 8 layers, apply twelve relation-specific 64×64 transforms and one self 64×64 transform to 80 node embeddings; sum the relation-neighbor messages, add the residual, apply LayerNorm and ReLU. Relation maps have no bias; LayerNorm has learned scale and offset. Project the 4 node features to width 64. The symmetric query input has 192 values (`h_a+h_b`, `abs(h_a-h_b)`, `h_target`), followed by Linear(192,128), ReLU, and Linear(128,6). No dropout. This sharpens an underspecified draft for accounting only; the final protocol must freeze it or replace the estimate before data.

## Arithmetic results

- **452,806 parameters**, or 1,811,224 bytes for float32 inference weights (about 1.73 MiB).
- Parameter, gradient, and two Adam-state arrays require at least 7,244,896 bytes (about 6.91 MiB), excluding framework/runtime and intermediate activations.
- Encoder forward pass: 34,078,720 multiply-accumulate operations (MACs) per graph under the stated dense relation-projection implementation. Query head: 25,344 MACs/query, or 26,763,264 for all 1,056 queries.
- At the draft maximum of 500 fit graphs ×50 epochs ×3 model seeds, the upper bound is 2.556 trillion encoder-forward MACs plus 2.007 trillion query-head-forward MACs if every query is used. The registered sampler's actual query count may be lower. Backpropagation and optimizer work are excluded, so this is not a total training compute estimate.
- Dense graph, batch size 4: an edge-message tensor for one layer is 1,310,720 bytes (1.25 MiB); all eight node hidden activations are 655,360 bytes (0.625 MiB) if retained; all query-head inputs and hidden values are 3.09 MiB and 2.06 MiB if materialized together. These are tensor shapes, not measured peak memory; autograd retention and implementation details change actual RSS.
- If each Q setting (1,16,64,256) is timed as an independent full route, 10 repeats across 500 confirmation graphs and one marker plus three GNN seeds implies 80,000 graph encodings total (20,000 per Q setting). If setup is shared across all four Q sizes, that count would instead be 20,000. The registered timing boundary must settle this before preregistration. Query-head timing rows total 5,055,000 across the Q sum, three GNN seeds, and ten repeats.

R86's previously recorded timing projection belongs to its different depth-5–8 untyped reachability architecture and cannot be transferred to R107. This static R107 calculation cannot establish actual run duration or CPU feasibility. A later shape-only tensor benchmark may measure backend runtime and peak RSS without graph examples, but it is not part of this record and must not be represented as R107 data or quality evidence.

## Decision and remaining gates

No R107 data or model operation is authorized by this preflight. Keep the study `NOT_PREREGISTERED`. Before any generation, still resolve the serving query interface and label blindness, exact RNG/noise procedure, lineage/isomorphism policy, source-page citations, metric/bootstrap aggregation, timing setup amortization, and independent source/code review bound to a clean commit. Then perform a data-free measured tensor/backend preflight if needed to establish actual resource feasibility. No H1, H2, H3 result or historical-cause claim follows from these counts.
