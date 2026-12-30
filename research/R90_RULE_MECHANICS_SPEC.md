# R90 mechanics specification: bounded family-relation closure

Date: 2026-12-07. Status: **DATA-FREE MECHANICS SPECIFICATION; no corpus rows generated.** This file freezes the small symbolic core for an initial implementation audit. Natural-language templates, data partitions, and any modeling protocol remain open and must be frozen before generation.

## Typed graph schema

Each fact is an ordered pair `(relation, subject, object)` where `relation ∈ {parent, sibling, spouse}`. `parent(x,y)` means `x` is a parent of `y`. `sibling` and `spouse` are symmetric and are normalized by storing both directions; `parent` is directed and is never implicitly reversed. Entities are opaque IDs.

The three derived query labels are:

1. `grandparent(x,z)` iff there is a `y` such that `parent(x,y)` and `parent(y,z)`.
2. `aunt_uncle(x,z)` iff there is a `y` such that `sibling(x,y)` and `parent(y,z)`.
3. `step_parent(x,z)` iff there is a `y` such that `spouse(x,y)` and `parent(y,z)`, and `parent(x,z)` is absent.

Queries are binary and return yes/no under a complete-knowledge, closed-world interpretation. The negative guard for `step_parent` is explicit in both systems. No gender, biology, legal status, or open-world assumptions are implied: this is a formal benchmark relation algebra, not a claim about all real families or linguistic annotation.

## Two execution routes

**M (marker route):** Start a marker at the query source and propagate it along typed outgoing edges according to the frozen two-edge path patterns. For `step_parent`, additionally require the spouse-parent path and reject a direct parent edge to the target. The runtime returns whether the query target receives the expected relation marker.

**O (independent oracle):** Use explicit relational joins over separate `parent`, `sibling`, and `spouse` pair sets. Determine each output by constructing candidate middle-entity joins and applying the direct-parent guard. Do not call the marker executor from the oracle or share its path traversal helper.

Both take the same canonical facts and query. Their equivalence on hand-authored fixtures is a mechanics result only; it does not validate any sentence parser or dataset.

## Data-free fixture coverage

Before generating fit/development rows, write fixed expected-result fixtures for all three positive rule paths, inverse parent direction, sibling/spouse symmetry, a missing-edge negative, a distractor path with the wrong relation order, multiple candidate middle nodes, a direct-parent exclusion for the step-parent rule, duplicate facts, and a cycle. Use a separate verifier that checks M and O against the literal expected booleans and records each fixture ID. Any mismatch blocks text or model data generation until a new preregistered correction is documented.

## Still open before generation

- Natural-language assertion and query grammar with transparent meaning and lineage IDs.
- Deterministic split by theory/proof family and linguistic template lineage, plus duplicate checks.
- Parser A specification and its adequacy rationale; no weakening after observing development outcomes.
- MiniLM asset/runtime pin and linear decoder interface for B.
- Inference family, fit/dev sampling parameters, and freeze manifest.

Do not generate benchmark records until these are frozen and the mechanics audit passes. H1/H2/H3 remain `NOT_RUN`.
