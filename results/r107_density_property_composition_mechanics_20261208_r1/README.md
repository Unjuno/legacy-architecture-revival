# R107 per-property density composition mechanics — attempt 001

**Status:** data-free descriptive diagnostic. It does not validate semantic labels, graph generation, task difficulty, or model performance.

## H / T / D / C / U

- **H:** The parity density assignment does not materially skew per-property witness path lengths over the fixed candidate IDs.
- **T:** Replay the ten-path witness-length counter stream for all 1,500 candidate IDs; summarize each Table-2 property by density and paired cluster. No graph record or label is constructed.
- **D:** Property-instance mean edges, sparse vs dense: Elaboration 4.987/5.001; Ref 2.013/1.991; Filler 3.968/3.972; View 5.024/4.959; Constraint 2.972/3.011. Across 60 clusters, paired mean differences are small on average (−0.013, +0.021, −0.004, +0.066, −0.041 respectively). No inferential threshold exists; no PASS/FAIL conclusion.
- **C:** Aggregate path lengths may conceal differences in direction/order, collision class balance after noise, or learning difficulty.
- **U:** Deterministic fixed streams, no independent review, no alternative randomization comparison, and no task/model evaluation.

The result narrows one concern about path-length composition but leaves Amendment 009 provisional. A reviewer should examine relation/path composition and the allocation rule before preregistration. Reproduce with:

```bash
python scripts/check_r107_density_property_composition.py
```

The runner and required generator/stream sources are snapshotted under `source/` and hash-bound in `SOURCE_SNAPSHOT_SHA256SUMS`. See [Amendment 011](../../research/R107_DESIGN_DRAFT_AMENDMENT_011.md).
