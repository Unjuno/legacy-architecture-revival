# R107 design draft amendment 010: density-allocation composition audit

Status: **data-free composition diagnostic; no preregistered task data, graph records, labels, or models generated.** After the graph-ID density rule in Amendment 009 was proposed, inspect whether its graph-index parity is associated with the SHA-counter witness-length stream used by the ten planted paths.

## H / T / D / C / U

- **H:** The alternating 12/13 graph-index assignment does not materially skew planned witness-path fact counts by density over the fixed candidate seed allocation.
- **T:** For all 1,500 proposed `(split, cluster seed, graph index)` slots, replay only the `witness_lengths` counter stream and sum the ten path lengths using the generator's written path order. Group by density and split; compare sparse and dense within each of 60 cluster units. No `generate_record` call, noise draw, graph assembly, label oracle, or model.
- **D:** Descriptive mechanics result: sparse `n=750`, mean 37.952 witness facts (population SD 3.224, range 28–49); dense `n=750`, mean 37.916 (SD 3.124, range 25–49). Per-split means differ by at most 0.228 facts. The mean of 60 within-cluster sparse-minus-dense mean differences is 0.033 facts (sample SD 1.314; range −2.878 to 3.538). No inferential test or acceptance threshold was preregistered; this is not a pass on study validity.
- **C:** The fixed hash-counter streams are deterministic; seed/index arrangement may still interact with other generator components or graph-level outcomes. Equal means do not rule out effects on path/property composition, class balance, or downstream learnability.
- **U:** This checks only total witness-edge count for this exact candidate seed schedule. It does not independently verify semantic mappings or estimate population uncertainty. External review should examine the parity rule and consider a balanced randomization if it creates dependence.

The result reduces one narrow concern about overall path-size balance but does not settle the design-confound question. Keep Amendment 009's rule provisional until independent review; R107 stays `NOT_PREREGISTERED`. See the [report](../results/r107_density_composition_mechanics_20261208_r1/README.md) and [runner](../scripts/check_r107_density_composition.py). Overall objective **ACTIVE / NOT COMPLETE**.
