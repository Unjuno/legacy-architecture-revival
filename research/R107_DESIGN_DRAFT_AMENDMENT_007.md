# R107 design draft amendment 007: permutation orientation and noise indexing

Status: **pre-data contract clarification; not preregistered; no graph or labels generated.** This resolves the remaining ambiguous mapping directions in amendment 002/006 before the generator is implemented.

## Node permutation orientation

The Fisher–Yates output array `new_to_old` has length 80; position `new_id` stores the corresponding `old_id`. Construct the inverse map `old_to_new = {old_id: new_id for new_id, old_id in enumerate(new_to_old)}`. Replace every old node reference in facts, marker origins, candidate targets, and any path witness manifest using `old_to_new`. Keep the array and both-direction mapping in the manifest. The pre-permutation and canonical post-permutation graph hashes are computed over the graph input schema with the same metadata and node references before/after transport.

## Lexicographic noise-fact index

The finite primitive-fact universe is source-major, then relation rank `I,D,S,C,F,V`, then target-major with self-pairs omitted for each source. For a uniformly drawn integer `u` in `[0, 80*6*79)`, decode:

```text
source, rem = divmod(u, 6*79)
label_rank, target_offset = divmod(rem, 79)
target = target_offset + (target_offset >= source)
label = LABEL_ORDER[label_rank]
```

This is exactly the amendment-002 lexicographic order over `(source,label,target)` after excluding self-pairs. If `(source,label,target)` is already a witness/noise fact, reject it and draw again from the same `noise_facts` counter stream; otherwise insert it. Stop when the total primitive-fact count (witness plus noise) reaches the fixed density count. Preserve every attempted index, collision rejection count, and final stream counter summary. This defines a deterministic sampler without library PRNG or a materialized 37,920-row universe.

The correction is design-only. No synthetic graph or class vector has been generated. See [amendment 002](R107_DESIGN_DRAFT_AMENDMENT_002.md), [amendment 006](R107_DESIGN_DRAFT_AMENDMENT_006.md), and the [primary-source audit](R107_PRIMARY_SOURCE_AUDIT_001.md). Overall objective remains **ACTIVE / NOT COMPLETE**.
