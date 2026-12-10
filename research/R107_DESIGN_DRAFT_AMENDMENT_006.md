# R107 design draft amendment 006: fixed witness identities and draw order

Status: **pre-data design clarification; not preregistered; no graph or label generated.** Amendment 002 fixed the RNG primitive but left the ten path halves needed for five Table-3 witness pairings without a complete identity/draw order. This amendment freezes that deterministic schedule before implementation or data access. It also adopts amendment 005's terminology: labels are candidate collision proposals, not accepted semantic inferences.

## Fixed witness pairing assignments

Before node permutation, marker origins are `m00..m11` at node IDs `0..11`, and candidate targets are node IDs `12..27`. Use five distinct witness queries:

| Table-3 path pair (left, right) | Marker IDs | target | candidate classes |
|---|---|---:|---|
| Elaboration, Elaboration | m00, m01 | 12 | Double Elaboration |
| Elaboration, Ref | m02, m03 | 13 | Elaboration |
| Ref, Ref | m04, m05 | 14 | Reference Resolution |
| Constraint, View | m06, m07 | 15 | View Application |
| Elaboration, Filler | m08, m09 | 16 | Concretion; Relation Concretion |

Markers m10/m11 and candidate targets 17–27 receive no planted witness. They remain available to the full query universe and may still participate in collisions due to distractor facts. A class bit is positive whenever the corresponding source-transcribed Table-2 halves meet at that query target and the Table-3 pair permits the class. This is candidate-generation ground truth for the fixed operation, not accepted inference truth.

## Exact path-length and node-allocation order

Each pairing above creates two separate path-half instances, including separate Elaboration instances when the same property occurs in multiple pairings. For deterministic random draws and interior-node allocation, sort the ten path instances by:

1. property order `Elaboration`, `Ref`, `Filler`, `View`, `Constraint`;
2. pairing row order shown above (0–4);
3. left path before right path within a row.

For each sorted path, visit its D* slots left-to-right in the exact Table-2 expression and draw `randbelow(3)` from that graph's `witness_lengths` stream. Then construct its path from the assigned origin to the assigned target. Allocate `path_length - 1` fresh interior node IDs sequentially starting at 28, in the same sorted path order; endpoints are not allocated from the interior pool. An inverse traversal of `(label, inverse=true)` from current node to next emits the primitive directed fact `(next,label,current)`; forward traversal emits `(current,label,next)`. Insert edges for a path in its path-expression order. No interior node may be shared between distinct path instances. The maximum total interior allocation is 43 nodes (IDs 28–70), within the 52 unassigned-node pool.

Only after all witness facts are inserted, sample distinct noise facts from the amendment-002 lexicographic primitive-fact universe until the graph reaches exactly 160 sparse or 640 dense facts total, including witnesses. Finally apply the already specified Fisher–Yates permutation to all 80 node references. Preserve the fixed assignment table, path draw/allocation manifest, noise draws/rejections, and pre/post-permutation graph hashes.

## Reproducibility and scope

The assignments and ordering above are fixed, not sampled, so they introduce no RNG component. All stochastic choices remain determined by the per-graph streams in amendment 002. Implement only after this design clarification and test on hand-authored mechanics fixtures before any registered graph corpus. Do not create fit/dev/confirmation rows before a clean final source freeze and independent exact-commit review. Overall goal remains **ACTIVE / NOT COMPLETE**.
