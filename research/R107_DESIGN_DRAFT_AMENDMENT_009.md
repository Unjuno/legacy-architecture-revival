# R107 design draft amendment 009: collision-free density allocation

Status: **pre-data protocol correction; not preregistered; no registered graph or label generated.** A shape/resource review found the prior draft specified 250 sparse and 250 dense graphs per split, while graph identity was `split/cluster_root_seed/graph_index` with 20 clusters ×25 indices. Allocating each density independently over the same 0–24 index range would reuse every graph ID across densities. The density-to-ID allocation was underspecified.

## Frozen candidate allocation

For a split, define `cluster_ordinal = cluster_root_seed - first_seed_for_split`, where the first seeds remain fit 107011, dev 107101, and confirm 107201. For each `graph_index` in 0..24, assign:

```text
sparse iff (graph_index + cluster_ordinal) mod 2 == 0
dense otherwise
```

Each even-ordinal cluster contains 13 sparse and 12 dense IDs; each odd-ordinal cluster contains 12 sparse and 13 dense IDs. The 20 clusters therefore yield exactly 250 sparse and 250 dense IDs per split, all with unique `split/seed/index` identifiers. This alters only a previously unspecified assignment rule; graph families, fact counts, labels, queries, and outcome criteria are unchanged. This is a proposed frozen design amendment, not a preregistration or authorization to generate registered data.

The implementation now contains matching checks in `generator.density_for_id`, the generator's pre-generation guard, and the independent auditor's protocol-shape validation. These checks are data-free and do not invoke `generate_record`.

## Validation

- **H:** The deterministic allocation gives each split exactly 250 IDs per density and no ID collision across density assignments.
- **T:** Enumerate all 1,500 `(split, seed, index)` slots across three splits; compare generator rule and independent auditor expectation; count each density per split; inject one mismatched-density hand record into protocol-shape validation.
- **D:** `PASS_MECHANICS_ONLY`: 1,500 unique IDs; each split has 250 sparse and 250 dense slots; the independent auditor rejects an ID/density mismatch. No graph or label generation.
- **C:** The checker verifies allocation arithmetic and implementation agreement; it does not establish that this split design is statistically ideal or that structural density is not confounded with cluster/index ordering.
- **U:** The rule is newly specified and not externally reviewed. Future source review must inspect the exact implementation and review whether cluster-index parity creates a design confound. No semantic or performance hypothesis was tested.

## Resource context

Attempt 006 profiles 750 records per density (250 per split) using temporary noise-only graphs and unique IDs under this allocation. Full scan medians were 1.410/3.909 s for sparse/dense with no exact copies and 1.863/5.637 s with 10% injected copies, over three repetitions. These runs are exploratory and not a corpus resource gate; they exclude witnesses, generation/serialization, labels, models, and task inference. See [profile](../results/r107_duplicate_hash_profile_20261208_attempt006/README.md), [allocation check result](../results/r107_density_id_allocation_mechanics_20261208_r1/README.md), [runner](../scripts/check_r107_density_id_allocation.py), and [code](../experiments/faustus_r107/generator.py). R107 remains `NOT_PREREGISTERED`; overall objective **ACTIVE / NOT COMPLETE**.
