# R80 BN asset provenance screen — attempt 001

Status: **INVALID_METADATA_PARSER**. This attempt fetched only HTML catalog pages but the custom parser counted HTML void tags as nested elements, so it returned zero network entries. Preserve the report unchanged as an implementation failure. No BIF/CPT payload was accessed. Attempt002 corrected void-tag counting but retained a heading-matching failure; attempt003 fixes that matcher and identifies candidate catalog entries. The empty candidate list in this archive is not evidence that source assets are absent.
