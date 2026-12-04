# R8 WebNLG feasibility attempt r1 — interrupted

Status: **NOT_RUN / INTERRUPTED_BY_SOURCE_API_429**. The registered attempt downloaded and hash-recorded the pinned train/dev XML source (32 files, 2210658 bytes), then stopped during a redundant repository-tree metadata request with HTTP 429. No model training or prediction archive was produced. The official test split was not requested. The complete source manifest and this failure record are preserved.

This is an infrastructure failure, not a candidate result. The code will be corrected to reuse the already-fetched pinned source metadata, retry transient rate limits, and resume in a fresh result directory without changing sample selection, model, seed, or decision gates. See `FAILED_ATTEMPT.json`.

Upstream source and derived examples are subject to CC BY-NC-SA 4.0; see the manifest and protocol.

## Correction added after r2 source audit

The 32 cached XML files listed above are only the size-1 source files (16 categories each for train and dev), not the full seven-size train/dev inventory. The original filename filter excluded official size-2 through size-7 XML files, whose names are `<category>.xml` rather than `*_allSolutions.xml`. The attempted size sampling then hit HTTP 429. This cache is incomplete and must not be used for a valid rerun. See the [protocol correction](../../research/R8_WEBNLG_SEMANTIC_PARSING_PLAN.md#source-inventory-correction-and-invalid-run-record-2026-12-04).
