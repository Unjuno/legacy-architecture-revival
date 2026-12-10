# R107 density allocation composition mechanics — attempt 001

**Status:** data-free, descriptive. This is not a task result, a statistical equivalence test, or approval of the allocation rule.

## H / T / D / C / U

- **H:** The proposed parity-based density assignment does not create a notable difference in total planted path-edge count between sparse and dense slots over the fixed candidate seed schedule.
- **T:** Replay only the ten witness path length draws for all 1,500 proposed ID slots; summarize density, split, and paired cluster means. No complete record, noise set, label, or model is constructed.
- **D:** Sparse mean 37.952 facts (`n=750`, population SD 3.224, range 28–49); dense mean 37.916 (`n=750`, SD 3.124, range 25–49). Split means: fit 38.064 vs 37.888; dev 37.828 vs 38.056; confirm 37.964 vs 37.804. Across 60 paired clusters, mean sparse-minus-dense difference 0.033 facts (sample SD 1.314, range −2.878 to 3.538). No threshold or inferential test was registered; no PASS/FAIL decision about design quality.
- **C:** Similar total path-edge means do not guarantee the same property/path composition, class distribution, or learning difficulty. Other deterministic stream components may interact with density assignment.
- **U:** Results are descriptive of the frozen candidate IDs and path-length stream only. Independent review is still required; no semantic or performance claim is made.

## Reproduction

```bash
python scripts/check_r107_density_composition.py
```

The source runner and the generator path-order/stream helpers are snapshotted in `source/` and hash-bound in `SOURCE_SNAPSHOT_SHA256SUMS`. `generate_record` was not called. See [Amendment 010](../../research/R107_DESIGN_DRAFT_AMENDMENT_010.md).
