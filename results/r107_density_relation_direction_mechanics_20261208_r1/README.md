# R107 relation/direction composition mechanics — attempt 001

**Status:** data-free descriptive diagnostic. It does not establish semantic validity, class balance after noise, or model performance.

## H / T / D / C / U

- **H:** Density assignment does not skew fixed relation/direction traversal counts apart from random D* lengths.
- **T:** Replay the ten witness path instances on all 1,500 candidate ID slots and count every relation-direction traversal. No graph records are assembled.
- **D:** Fixed counts are equal in sparse/dense slots: I-forward 7,500; S-forward 3,750; S-inverse 750; C-forward 3,000; C-inverse 750; F-inverse 750; V-forward 750. D-forward is 11,214 sparse and 11,187 dense, or 14.952 vs 14.916 per graph. This is descriptive only; no acceptance threshold or inference was registered.
- **C:** Path composition is only the planted witness schedule. Noise interactions, ambiguity, collision proposal prevalence, and model difficulty are not measured.
- **U:** Fixed deterministic streams, no external source review, and no task data. It does not show equivalence or disprove a confound.

Reproduce with:

```bash
python scripts/check_r107_density_relation_direction.py
```

The runner and relevant source modules are snapshotted under `source/`, with hashes in `SOURCE_SNAPSHOT_SHA256SUMS`. See [Amendment 012](../../research/R107_DESIGN_DRAFT_AMENDMENT_012.md).
