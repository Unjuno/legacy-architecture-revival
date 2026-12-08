# R107 format and resource preflight draft 001

Status: **draft; not preregistered; no generated graphs or labels**. This document fixes a candidate data contract and count-based workload estimate. It is not a go-ahead to generate data. [Design draft amendment 001](R107_DESIGN_DRAFT_AMENDMENT_001.md) supersedes its provisional 5×100 graph-cluster plan and initial speed-ratio direction; [amendment 002](R107_DESIGN_DRAFT_AMENDMENT_002.md) fixes candidate RNG, query digest, split-isomorphism, timing-worker, and bootstrap details; [amendment 003](R107_DESIGN_DRAFT_AMENDMENT_003.md) records shape-only operator measurements that do not qualify the full route.

## Relation to existing implementations

R21's `run.py` stores each traversable adjacency item as `(label, inverse, target)` and its independent recognizer interprets five Table-2 regexes by pattern position. R107 may use these as source-reading references only. R21's graph generator, random inputs, outputs, and seeds are excluded. R86's frozen bitset/reachability and GNN routes operate on a different untyped task; none of their data, labels, query IDs, or checkpoints are R107 inputs. Reuse of general-purpose code requires a separate line-by-line audit and an explicit dependency in a future preregistration.

The R107 semantic implementation under comparison remains the partial nine-state recognizer in `experiments/faustus_minimal/marker_states.py`. It implements marker-state recognition and Table-3 proposals, not KODIAK's full agenda/acceptance behavior.

The proposed GNN layer is now made concrete for cost accounting (still draft): for each node matrix `H`, first project all nodes once through each of twelve relation matrices and one self matrix, then sum `H W_self + Σ_r A_r^T(H W_r)`, add residual `H`, apply LayerNorm and ReLU. Each `W_r` and `W_self` is 64×64 with no bias; LayerNorm has learned scale/offset. The node input is projected 4→64. The query vector is `[h_a+h_b, abs(h_a-h_b), h_t]` (192 values), followed by Linear(192,128), ReLU, Linear(128,6). No dropout. This explicit formula is a resource-estimate assumption; the final preregistration must either freeze it exactly or amend all estimates before data.

## Candidate canonical graph record

One graph record contains:

```json
{
  "schema": "r107-graph-v1",
  "node_count": 80,
  "primitive_facts": [[0, "I|D|S|C|F|V", 1]],
  "marker_origins": [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11],
  "candidate_targets": [12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27],
  "density": "sparse|dense",
  "generator_seed_cluster": 0
}
```

Primitive facts are directed and stored once as `(source,label,target)`. A worker deterministically projects each fact `(u,L,v)` into two traversal channels: `u -L_forward-> v` and `v -L_inverse-> u`. Both routes receive this same 12-channel input (six labels × forward/inverse). The marker automaton has only eight matching transition types: forward I,D,S,C,V and inverse F,S,C; it ignores the other four channels, as in R21. The GNN may learn from any channel in the supplied graph, which is part of the learned-executor comparison, not an input-data difference. This makes inverse traversal explicit without counting a fact twice in the graph's edge budget. Degree strata are based on primitive facts: 160 facts for sparse and 640 for dense, exactly; self-loops and duplicate `(u,label,v)` facts are rejected. The counts are targets, not promises that every node has that out-degree.

Node roles before permutation are fixed: 0–11 are marker origins; 12–27 are candidate targets; 28–79 are other nodes. Node features are constant bias, primitive-fact in-degree, primitive-fact out-degree, and origin bit. Candidate-target role and node ID are not supplied as features. Query tuple IDs name a source pair and a candidate target for evaluation/output only. Apply a fresh uniform node permutation after constructing witnesses and noise; all workers receive only the permuted graph and mapped marker/query references. The permutation is an input transformation, never a gold feature.

## Witness contract and labels

Each graph contains five positive witness pairings with distinct marker origins and disjoint internal nodes. Marker pairs are `(0,1)`, `(2,3)`, `(4,5)`, `(6,7)`, `(8,9)`; their shared target nodes are 12–16 respectively. Markers 10 and 11 have no planted witness, but may acquire noise-induced accepted paths. The five regex path languages, expressed as traversal steps, are:

| Property | Path language |
|---|---|
| Elaboration | `I D* S C D*` |
| Ref | `I D*` |
| Filler | `F_inverse S_inverse I D*` |
| View | `I D* V D* C_inverse` |
| Constraint | `I D* S` |

Each `D*` length is sampled independently and uniformly from `{0,1,2}`. A witness step with an inverse traversal inserts the underlying primitive fact in the opposite direction. Internal witness nodes are unique across all ten half-paths; only the paired endpoints (their designated origins and shared target) are shared. The maximum internal allocation is 43 nodes, below the 52-node non-role pool. The maximum witness-fact count is 53 (sum of the ten half-path lengths at every D*=2), below the 160 sparse budget, so witness-budget redraw is unnecessary. Witness facts are inserted before noise. Noise adds unique non-self facts until total primitive-fact count is exactly 160 or 640.

Table-3 labels are generated only by independent regex recognition followed by direct pair expansion, never by the marker transition table. The gold vector has six booleans in fixed order: Double Elaboration, Elaboration, Reference Resolution, View Application, Concretion, Relation Concretion. A bit is true for `(unordered marker pair,target)` exactly when both different markers have an accepted path half at that target and the corresponding unordered property pair maps to that Table-3 class. Elaboration/Filler maps to both Concretion bits. Multiple accepted paths for the same marker/property/target do not duplicate a query label. Every one of the 12-choose-2 = 66 marker pairs is combined with each of the 16 candidate targets, yielding 1,056 unique query tuples per graph.

The oracle is a separately implemented regex-position BFS with explicit epsilon and loop transitions for `D*`; it must not import `TRANSITIONS`, `ACCEPT`, `propagate`, or `propose_collisions`. It records accepted `(marker,target,property)` triples, deduplicates them, and directly expands the five unordered property-pair rules above. Hand-calculated fixtures must cover each regex (including zero and two D steps), inverse traversal, each Table-3 rule, same-marker rejection, duplicate path deduplication, and all six output bits. A fixture agreement is only mechanics evidence; bulk-data oracle agreement is a preregistration gate.

Noise generation must be a frozen deterministic procedure with a recorded seed, sampling primitive triples uniformly from the valid `(u,L,v)` space excluding self-loops and already-used facts. Exact duplicates are impossible by construction. Before generating a split, the algorithm and its stream derivation must be fixed. The current draft's proposed 5 seed clusters ×100 graphs per split and 3 splits gives 500 graphs/split. The ranges in R107 draft are only provisional and must not be treated as frozen until the clean preregistration.

## Static workload arithmetic (not runtime)

Given the current provisional counts:

- Queries: `500 graphs × 1,056 = 528,000` per split; 1,584,000 total over fit/dev/confirmation.
- Primitive facts: `250 ×160 + 250 ×640 = 200,000` per split; 600,000 over three splits.
- Fit sampling upper bound: at most 528,000 tuples if every tuple is positive or all negatives sampled; exact sample count depends on prevalence and is reported after generation.
- Marker recognition: 500 graphs/split ×12 origins ×5 regex languages, plus one collision expansion per graph. Actual visited states/edge scans depend on graph content and will be measured, not inferred from these counts.
- Full correctness scoring: all 1,056 query tuples for each route and graph. GNN query-head rows over confirmation and three model seeds: `500 ×1,056 ×3 = 1,584,000`; graph encodings: 1,500 (500 graphs ×3 seeds), absent a justified identical frozen encoder cache across model seeds.
- Timing query subset workload: `1 + 16 + 64 + 256 = 337` query calls per graph/workload setting. Ten paired repeats across 500 confirmation graphs and three GNN seeds imply 5,055,000 query-head rows and 15,000 graph-encoding calls if every seed is timed independently. Marker query lookup may batch all outputs; actual timings must include graph parsing, graph feature/channel construction, graph encoding/recognition, requested query work, and answer serialization. Report graph setup and marginal query time separately.

These are arithmetic counts, not FLOPs, wall time, energy, memory, or measured throughput. The [static preflight script](../scripts/preflight_r107_static_budget.py) turns the stated dimensions into parameter, major-tensor-size, and MAC upper-bound arithmetic without generating graph data, labels, random tensors, models, or predictions. Its output is archived at [static estimate](../results/r107_resource_preflight_20261208_r1/README.md). It assumes the matrix layer formula above and reports neither runtime nor peak RSS. Subsequent [shape-only operator probes](R107_DESIGN_DRAFT_AMENDMENT_003.md) measured CPU tensor costs without making R107 graph records; they exclude parsing, actual graph construction, training, marker execution and output I/O. Do not infer architecture superiority or full-route feasibility from these counts/probes. A complete resource plan with authorized budget and full-route estimate remains open.

## R107 H3-specific H/T/D/C/U refinement

- **H:** On this exact structured-input task, the partial marker executor is noninferior to an adequate relational GNN within 1 pp on exact six-bit query accuracy and macro-F1, while GNN/marker complete-path throughput at Q=256 has a cluster-bootstrap 95% lower bound of at least 2× and marker peak RSS does not exceed GNN.
- **T:** Generate new three-way lineage-disjoint graph splits from the frozen graph contract; run marker, independent regex oracle, and three GNN seeds with all 1,056 correctness queries. Fit-only labels determine training samples and class weights; dev alone determines checkpoints/thresholds; confirmation is unopened until adequacy and code/data contracts pass. Measure same-host complete route, and separately report graph setup, encoding/recognition, query work and serialization.
- **D:** The oracle and marker agree exactly on all six bits before scoring. Every GNN seed meets dev macro-F1 ≥0.95 and each class recall ≥0.90. Confirmation paired hierarchical 95% lower bounds for marker minus GNN exact accuracy and macro-F1 are both >−1 pp. At Q=256 the GNN/marker throughput ratio lower bound is ≥2; marker RSS ≤ GNN RSS. Otherwise record FAIL or NOT_RUN according to the frozen gate; never weaken a threshold after seeing confirmation.
- **C:** The generator may favor symbolic path matching or message passing; the GNN remains specialized to supplied graphs, and exact witness construction may not represent realistic semantic ambiguity. Results may reverse by density or Q. The partial recognizer may gain from task-revealing features unless candidate target role is kept out of the GNN. Both routes may also have unequal native/runtime optimizations.
- **U:** No generated evidence exists. This is not natural-language-to-structure, H1/H2, full FAUSTUS/KODIAK, broad efficiency evidence, or historical-cause evidence. The historical explanation remains unidentified.

## Gates before conversion to preregistration

1. Independently verify all five path expressions and six class mappings against Norvig (1989) tables/figures, recording exact page/table/figure locations.
2. Resolve whether graph target designation is an oracle-only query universe restriction or a legitimate runtime input interface; specify exactly how the serving worker receives allowable query IDs without a target-role feature leak.
3. Specify node permutation and split-isomorphism checks without requiring generation now. Reject duplicates under role-preserving directed edge-labeled isomorphism, or explicitly justify a different lineage/duplicate policy.
4. Define exact RNG derivation and noise sampling; demonstrate count feasibility analytically without materializing graphs. Address the positive-witness budget rejection probability and deterministic redraw semantics.
5. Freeze metric aggregation, bootstrap nesting, timing boundary, CPU/thread/backend policy, memory process boundary, software hashes, and allowed compute budget in the final preregistration.
6. Obtain independent source/code review bound to the exact clean commit. Until all gates clear, status remains draft and no R107 corpus is generated.
