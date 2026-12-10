# WHiC exact target-occurrence breakdown attempt001

Date: 2026-12-10. Status: **PASS_TARGET_OCCURRENCE_AGGREGATE_ONLY**.

The registered 3×3 count matrix over exact whitespace-token matches reconciles to all train/dev rows remaining after the one cross-split pair-group exclusion. The `left=1,right=1` cells reproduce the prior exact-only eligibility counts (11,475 train; 1,217 dev). Most excluded rows have one target present exactly once and the other absent; repeated exact matches are a smaller part. This is aggregate-only and does not reveal whether punctuation, morphology, or other context differences caused a miss.

No labels, row text, target strings or IDs were emitted. Test remains sealed; no model was fitted. See `raw_output.json` and the preregistration in `NATLOG_WHIC_TRAIN_DEV_INTEGRITY_AMENDMENT_002_20261210.md`.
