# FOLLIE source and split metadata preflight

**Outcome: `METADATA_COUNTS_MATCH; SOURCE_ROW_ASSIGNMENT_UNVERIFIED; NO_PAYLOAD_ACCESSED`.** On 2026-12-08 07:52 UTC, read-only GitHub and Hugging Face metadata APIs were checked at pinned revisions. The Hugging Face dataset server reports 19,983 rows and 22 columns: train 4,423, validation 3,594, test 11,966.

These totals exactly match the source counts in FOLLIE paper Table 4: train is the 4,423 SICK-FR training rows; validation count equals RTE3-FR dev + SICK-FR dev + XNLI-FR dev (790 + 492 + 2,312); test count equals DACCORD + FraCaS-FR + GQNLI-FR + RTE3-FR test + SICK-FR test + XNLI-FR test (952 + 346 + 300 + 790 + 4,884 + 4,694). This equality is an arithmetic check only; no source IDs were joined to release rows. It identifies a major source-mix shift: training is SICK-FR only while test pools six sources.

GitHub was pinned to `mskandalis/follie-dataset` commit `ff57bb25eb063bcb97e505608c85e66e89cd690b`; only repository/license metadata, README/LICENSE metadata, and tree paths/byte sizes were requested. Hugging Face was pinned to `maximoss/follie` revision `7fdca9873c0e988b08a4f426c70209cc9aef018b`; only dataset card, split, and size metadata endpoints were requested. No Parquet URL, Git LFS file, TSV file, or row/example content was requested.

The author paper and Hugging Face card declare CC BY-NC-SA 4.0 for the dataset. The GitHub API reports BSD-2-Clause at repository root. This archive does not resolve the intended scope of that repository license or the rights lineage of the six upstream sources. The candidate remains pre-payload and requires a source-rights review before data use.

## Reproduction

```sh
python scripts/audit_follie_release_metadata.py \
  --output /tmp/follie_release_metadata.json
```

The checker refuses to overwrite an existing report. The observed API results are [`release_metadata.json`](release_metadata.json); SHA-256 values are in [`SHA256SUMS`](SHA256SUMS).
