# Controlled property-inheritance generator and oracle specification 001

Data-free implementation specification for [study preregistration 001](CONTROLLED_PROPERTY_INHERITANCE_H1_H2_H3_PREREGISTRATION_001.md). No examples have been generated.

## Generator contract

Implement the frozen JSON manifest at [`study_spec_001.json`](../experiments/controlled_property_inheritance/study_spec_001.json) as a deterministic per-world generator. The stable input key is `(study seed, partition, scale, world index)`; use SHA-256 of `legacy-ar:controlled-property-inheritance:v1:{study_seed}:{partition}:{scale}:{world_index}`, with the first 128 digest bits interpreted little-endian as the PCG64 seed. Do not use global RNG state. Emit no data until the script and independent verifier are frozen and committed.

For each world:

1. Create exactly E entity IDs, C category IDs, and V value IDs for one registered scale.
2. Derive one surface-label permutation per `(seed, scale, symbol kind)` from the registered symbol-key format, fixed across partitions but independent across seeds. Apply composition residue rules to canonical indices before translating them to these surface labels. Choose a bijection from categories to values satisfying the partition's category/value residue constraint. Assign entities to categories with exactly E/C entities per category and satisfy the entity/category constraint.
3. Render all `instance_of` and `has_property` edges only with templates assigned to that partition; randomize the fact list. Render one fixed-form query per entity and one answer per query.
4. Preserve one query per entity, then select the registered query-count subsets by the independently seeded query-order permutation, without replacement. Keep answer/proof fields outside model input. Amendment 001 is the authoritative correction to the initial count paragraph.
5. Assign globally unique, deterministic world/query/fact IDs. Preserve the generator configuration, counts, hashes, and audit report; never store test labels in fit-time features.

The finite grammar A receives only the training partition's template forms. The learned B route sees training text and exact fact-level triple targets. D receives raw facts plus one question and must emit one schema-valid answer. H2 C receives D-extracted facts once per static world; runtime loads only the canonical sparse graph and the fixed query parser. H3 compares the marker and graph-MLP using the same canonical structured graph/query tensors from the independent oracle.

## Independent oracle contract

Implement the audit separately from the generator source and do not import generator helper functions. For each world, reconstruct the gold maps from the emitted relation records using an independent seed-keyed specification, then check:

- exact E/C/V counts, unique identifiers, balanced partition/scale counts, and no world-ID or sample-key overlap;
- every assignment edge obeys the registered partition residue rule, every entity has exactly one category, every category exactly one property, and the category-to-value map is bijective;
- each query references one known entity and has exactly one two-edge derivation; answer equals that derivation's terminal value; the saved proof contains exactly the two required fact IDs in order;
- surface text is an exact rendering of its annotated structured fact/query under the declared template inventory, with no unrecognized form or relation leakage;
- held-out template families are absent from training examples; every category, value, and entity-position symbol occurs in all partitions; train/dev/confirmation composition cells are disjoint as declared;
- query subsets are unique, reproducible, and nested only where specified; all file counts and SHA-256 hashes reproduce.

The verifier writes aggregate errors only and must include negative fixtures that independently mutate relation, answer, support ID, partition, template family, graph ID, and composition-cell assignment. The mechanics runner may use at most two tiny train/development fixtures per partition (one per scale), writes them only under a temporary directory, and deletes them before exiting. These are data-free software/mechanics fixtures, not the registered training/development dataset or benchmark results. It must prove byte-identical regeneration for one fixture key and reject each mutation with the expected audit code. A complete pass is a prerequisite for generating the registered training or development worlds.

## Current state

The generator, independent auditor, and temporary mechanics runner were frozen and committed at `e130f44`. Mechanics attempt 001 passed eight temporary worlds and seven negative fixtures; see the [attempt archive](../results/controlled_property_inheritance_mechanics_20261208_attempt001/README.md). No registered dataset examples or model evaluations exist. Model local-file hash verification and CPU load/budget profiling remain open. Overall objective remains ACTIVE / NOT COMPLETE.
