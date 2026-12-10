# R107 design draft amendment 011: per-property density composition check

Status: **data-free diagnostic, not an experiment on generated graphs; no labels/models or registered records.** This follows Amendment 010 by checking whether similar aggregate witness sizes conceal density differences in individual Table-2 path families.

## H / T / D / C / U

- **H:** The parity density assignment does not materially skew the per-property D* path-length distributions over the fixed candidate seed schedule.
- **T:** Replay the `witness_lengths` SHA-counter stream for all 1,500 slots and record each ordered path-instance length by its Table-2 property. Summarize by density, split, and 60 paired cluster units. Do not call `generate_record` or evaluate a label/model.
- **D:** Descriptive property-instance means (sparse vs dense): Elaboration 4.987 vs 5.001; Ref 2.013 vs 1.991; Filler 3.968 vs 3.972; View 5.024 vs 4.959; Constraint 2.972 vs 3.011. Across 60 cluster-paired property means, sparse-minus-dense differences average −0.013, +0.021, −0.004, +0.066, and −0.041 facts, respectively. No inferential test or equivalence margin was preregistered. This is not a PASS/FAIL design decision.
- **C:** These summaries cover path lengths, not path identities, relation direction composition, candidate-label prevalence after noise, or model difficulty. The chosen seeds are deterministic and fixed.
- **U:** No independent review, no randomized allocation comparison, and no task outcomes. Low observed mean differences reduce one narrow concern but cannot prove absence of allocation confounding.

Keep the density rule provisional until independent review decides whether parity allocation is acceptable or should be replaced by a balanced randomized schedule frozen before data generation. R107 remains `NOT_PREREGISTERED`. See the [report](../results/r107_density_property_composition_mechanics_20261208_r1/README.md) and [runner](../scripts/check_r107_density_property_composition.py). Overall objective **ACTIVE / NOT COMPLETE**.
