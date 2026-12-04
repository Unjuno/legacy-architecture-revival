# R8 WebNLG feasibility attempt r1 — interrupted

Status: **NOT_RUN / INTERRUPTED_BY_SOURCE_API_429**. The registered attempt downloaded and hash-recorded the pinned train/dev XML source (32 files, 2210658 bytes), then stopped during a redundant repository-tree metadata request with HTTP 429. No model training or prediction archive was produced. The official test split was not requested. The complete source manifest and this failure record are preserved.

This is an infrastructure failure, not a candidate result. The code will be corrected to reuse the already-fetched pinned source metadata, retry transient rate limits, and resume in a fresh result directory without changing sample selection, model, seed, or decision gates. See `FAILED_ATTEMPT.json`.

Upstream source and derived examples are subject to CC BY-NC-SA 4.0; see the manifest and protocol.
