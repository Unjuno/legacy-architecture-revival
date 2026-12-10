# R89 public issue-example containment audit

Date: 2026-12-07. Status: **18/18 issue examples matched the pinned corpus by strict normalized text; quarantine 17 rights-verified rows and all their link components.** This is an exposure-control result, not a validation of reported errors or remaining annotations.

## Deviation

During public repository-history review, an API response included the body of official GitHub issue #2, which contains token-level examples with labels. This was unplanned access before an R89 split existed. The event and post-access containment protocol are recorded in [the deviation memo](../../../research/R89_UP_ISSUE_EXPOSURE_CONTAINMENT.md). No model fitting, partitioning, or performance evaluation occurred.

## Result

A hash-only scan parsed 18 examples from issue #2; no examples were unparseable. All 18 matched the pinned 378-record source under the strict NFC/casefold/whitespace normalization used in the provenance audit; none required punctuation normalization. Seventeen match records in the 371-row provenance-verified candidate subset, and one corresponds to a row already unresolved for source rights. The 17 verified rows lie in 17 separate singleton components in the 2026-12-05 Tatoeba link graph. Quarantine those 17 rows/components from all future fit, development, and confirmation use. After the seven source-rights exclusions and 17 exposure exclusions, at most 354 rows remain as a future candidate; no use is authorized by this count.

The repository issue was open with zero comments at retrieval. Its reports concern eight possible defect categories, but remain unadjudicated. This audit does not establish that every reported annotation is erroneous or that any remaining annotation is reliable. Issue #1 separately reports missing `ARGS:SPAN`; the pinned file declares only predicate sense and argument heads.

## Reproduction

```bash
python scripts/audit_up_issue_example_overlap.py \
  --input /path/to/locally-held-licensed-vi_tatoeba-gold.conllup \
  --components results/r89_translation_family_preflight_20261207_r1/link_components.json \
  --output /tmp/r89-issue-overlap.json
sha256sum -c results/r89_issue_example_containment_20261207_r1/SHA256SUMS
```

The runner fetches the public issue body and pinned corpus in memory, compares exact normalized hashes, and emits only issue headings, hashes, counts, and link-component keys. It does not print or save sentence text, token rows, or role labels. The artifact is not a model or architecture result. R89 remains parked before fitting; H1/H2/H3 are `NOT_RUN`.

Attempt 001's false zero-example parser output is retained under [`attempt001/`](attempt001/README.md), including why it was superseded. The source citation and repository metadata fingerprints are in [`sources.json`](sources.json).
