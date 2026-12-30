# HRR paper saved-aggregate cross-check — attempt 002

**Status: `PASS_SAVED_AGGREGATES_MATCH_PAPER_ROUNDED_VALUES`; not a model replay.** This attempt reads six aggregate JSON files already published in the author repository at commit `5f776f151c49106c5c34204b3c0db00feb0a61e2`. `source_manifest.json` records each Git blob ID, byte count, and SHA-256. The snapshots contain aggregate metrics only, not benchmark rows or predictions. The author repository root declares an MIT license for its software; dataset rights were not assessed.

Run from the project root:

```bash
python scripts/audit_hrr_public_aggregate_snapshots.py
sha256sum -c results/hrr_zero_shot_paper_source_audit_20261226_attempt002/SHA256SUMS
```

The saved full-test MRR values match the rounded paper numbers. The five saved hop-2 atomic-probe means and population standard deviations also match the paper's reported rounded values. The code reports vocabulary size 14,778 and chance `1/14,778`; the paper states 14,541 entities plus 237 relations, so the source's shared head/relation/tail token table also expands the entity decoder to relation-token IDs.

This checks only consistency between the author's saved aggregate files and their arithmetic summary. It does not reproduce model training, predictions, the underlying dataset, or the paper's conclusions. No raw task rows, predictions, checkpoint files, dataset payload, paid compute, or external inference service were accessed or used.
