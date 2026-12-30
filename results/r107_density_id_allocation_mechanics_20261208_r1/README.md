# R107 density/ID allocation mechanics — attempt 001

**Status:** `PASS_MECHANICS_ONLY`, data-free. This checks a newly specified split-assignment rule, not the suitability of that rule for the eventual study. No graph records, labels, or models were generated.

## H / T / D / C / U

- **H:** The proposed deterministic density allocation provides 250 sparse and 250 dense unique `split/seed/index` IDs in each 20-cluster ×25-index split.
- **T:** Enumerate all 1,500 ID slots; compare the generator allocation helper against the independent auditor's expected rule; verify per-split counts and global ID uniqueness; pass a mismatched-density hand record to the protocol-shape validator.
- **D:** `PASS_MECHANICS_ONLY`: 1,500 unique IDs, 250 sparse and 250 dense in fit/dev/confirm; the auditor rejects the mismatched-density record.
- **C:** This only tests the arithmetic and implementation agreement. A parity allocation might interact with cluster/index characteristics or random streams; that needs independent design review.
- **U:** The allocation is newly proposed, unpreregistered and not independently reviewed. No graph-generation, label, task-quality, or runtime claim is established.

## Reproduction

```bash
python scripts/check_r107_density_id_allocation.py
```

This result archives the runner and the relevant auditor/generator sources under `source/`, with `SOURCE_SNAPSHOT_SHA256SUMS`. The overall program remains ACTIVE / NOT COMPLETE; R107 remains `NOT_PREREGISTERED`.
